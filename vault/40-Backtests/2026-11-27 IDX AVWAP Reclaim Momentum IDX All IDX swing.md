---
type: backtest
strategy: "[[IDX AVWAP Reclaim Momentum]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-27
---
# 2026-11-27 IDX AVWAP Reclaim Momentum IDX All IDX swing

**Pooled result: works on 117 of 360 stocks with trades (831 tested); pooled OOS expectancy +0.04R over 701 trades: positive but below the gates (needs 0.15R and profit factor 1.3)**

Spec `strategies/idx-avwap-reclaim-momentum.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 831 / 360 / 117 |
| Positive share of stocks with trades | 32.5% |
| Median OOS expectancy (R) | -0.274 |
| Pooled OOS trades | 701 |
| Pooled OOS expectancy (R) | 0.043 |
| Pooled OOS win rate | 30.7% |
| Pooled OOS profit factor (in R) | 1.10 |
| Average trade, % of the position (net) | -0.31 |
| Average winner, % of the position (net) | 22.99 |
| Trades reaching the 10% minimum | 15.5% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 158 / 246 / 0.231 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 2 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 701 | ✅ |
| min_profit_factor | 1.30 | 1.10 | ❌ |
| max_drawdown_pct | 25 | 74.30 | ❌ |
| min_expectancy_r | 0.15 | 0.04 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.06 | ❌ |
| must_survive_2x_costs | True | 0.17 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **115,795,125** (15.80%), max drawdown -6.8%, 87 trades taken, 614 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:ARCI | 3 | 66.7 | 8.65 | 2.186 |
| IDX:TAPG | 4 | 75.0 | 27.41 | 2.145 |
| IDX:ASGR | 3 | 33.3 | 5.37 | 2.013 |
| IDX:DEWA | 4 | 75.0 | 57.84 | 1.935 |
| IDX:BRMS | 4 | 75.0 | 6.79 | 1.586 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BCIP | 3 | 0.0 | 0.00 | -0.788 |
| IDX:TOOL | 3 | 0.0 | 0.00 | -0.786 |
| IDX:DFAM | 3 | 0.0 | 0.00 | -0.737 |
| IDX:PAMG | 3 | 0.0 | 0.00 | -0.736 |
| IDX:PSDN | 4 | 0.0 | 0.00 | -0.680 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2183 | 0 |  |  |  | -1.025 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2183 | 2 | 50.0 | 3.29 | 0.173 | 0.831 | 0.33 | -1.0 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BMRI__1d` |
| IDX:DCII | PT DCI Indonesia Tbk | 1420 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DCII__1d` |
| IDX:BREN | PT Barito Renewables Energy Tbk | 748 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BREN__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BYAN__1d` |
| IDX:AMMN | PT Amman Mineral Internasional Tbk | 811 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AMMN__1d` |
| IDX:ASII | PT Astra International Tbk | 2182 | 3 | 33.3 | 0.96 | -0.009 |  | -0.09 | -2.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -0.685 |  | -0.67 | -1.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2183 | 1 | 0.0 | 0.00 | -0.429 |  | -0.43 | -1.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 2183 | 2 | 100.0 |  | 3.984 | -0.561 | 7.77 | -2.4 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SRAJ__1d` |
| IDX:MPRO | PT Maha Properti Indonesia Tbk | 1980 | 1 | 100.0 |  | 5.255 |  | 5.13 | -2.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MPRO__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 2183 | 3 | 33.3 | 0.07 | -0.205 |  | -0.58 | -1.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 2183 | 4 | 50.0 | 3.31 | 0.774 |  | 2.97 | -2.1 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 2182 | 1 | 100.0 |  | 2.003 |  | 1.99 | -0.4 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2182 | 1 | 0.0 | 0.00 | -1.809 | -0.591 | -1.55 | -1.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-UNTR__1d` |
| IDX:AADI | PT Adaro Andalan Indonesia Tbk | 469 | 1 | 100.0 |  | 2.499 |  | 2.42 | -1.5 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AADI__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HMSP__1d` |
| IDX:EMAS | PT Merdeka Gold Resources Tbk | 286 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-EMAS__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2183 | 2 | 0.0 | 0.00 | -0.672 |  | -1.33 | -1.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2182 | 3 | 66.7 | 0.98 | -0.004 |  | -0.01 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ADRO__1d` |
| IDX:PANI | PT Pantai Indah Kapuk Dua Tbk | 1997 | 4 | 25.0 | 2.80 | 0.876 | 11.533 | 3.10 | -3.7 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PANI__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 2183 | 3 | 66.7 | 3.78 | 0.652 | 8.185 | 1.89 | -2.2 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2183 | 2 | 50.0 | 0.74 | -0.062 |  | -0.10 | -0.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2183 | 2 | 50.0 | 0.14 | -0.314 |  | -0.62 | -0.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-UNVR__1d` |
| IDX:BRIS | PT Bank Syariah Indonesia Tbk | 2090 | 2 | 50.0 | 0.57 | -0.218 | 7.292 | -0.45 | -1.4 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BRIS__1d` |
| IDX:MORA | PT Mora Telematika Indonesia Tbk | 1033 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MORA__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2183 | 1 | 100.0 |  | 1.460 |  | 1.45 | -1.4 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BNLI__1d` |
| IDX:CDIA | PT Chandra Daya Investasi TBK. | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CDIA__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 2183 | 4 | 25.0 | 10.49 | 0.527 |  | 2.10 | -2.7 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BUMI__1d` |
| IDX:PGUN | PT Pradiksi Gunatama Tbk | 1539 | 2 | 0.0 | 0.00 | -1.027 |  | -1.85 | -1.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PGUN__1d` |
| IDX:ADMR | PT Alamtri Minerals Indonesia Tbk | 1175 | 5 | 0.0 | 0.00 | -0.246 |  | -1.21 | -2.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ADMR__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2183 | 1 | 100.0 |  | 0.420 | -0.658 | 0.42 | -1.8 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AMRT__1d` |
| IDX:NCKL | PT Trimegah Bangun Persada Tbk | 861 | 2 | 50.0 | 43.80 | 0.154 | -0.010 | 0.30 | -2.1 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NCKL__1d` |
| IDX:CUAN | PT Petrindo Jaya Kreasi Tbk | 883 | 0 |  |  |  | 0.134 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CUAN__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 2183 | 3 | 33.3 | 0.43 | -0.154 | 2.349 | -0.45 | -2.3 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 2183 | 0 |  |  |  | 1.459 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 2183 | 4 | 75.0 | 6.79 | 1.586 | 2.202 | 6.27 | -4.0 | 5/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 2183 | 2 | 50.0 | 0.22 | -0.402 | -1.122 | -0.78 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 2183 | 2 | 100.0 |  | 1.209 |  | 2.28 | -2.4 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2182 | 0 |  |  |  | -0.314 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BNGA__1d` |
| IDX:MBMA | PT Merdeka Battery Materials Tbk. | 857 | 3 | 0.0 | 0.00 | -0.498 |  | -1.49 | -1.5 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MBMA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2182 | 0 |  |  |  | -0.144 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CPIN__1d` |
| IDX:PGEO | PT Pertamina Geothermal Energy Tbk | 891 | 1 | 0.0 | 0.00 | -0.288 | -0.638 | -0.28 | -0.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PGEO__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2182 | 2 | 100.0 |  | 0.299 |  | 0.59 | -2.5 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2182 | 4 | 25.0 | 3.40 | 0.229 | 0.056 | 0.84 | -1.8 | 5/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2182 | 0 |  |  |  | 0.660 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2182 | 0 |  |  |  | -0.473 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PTBA__1d` |
| IDX:TAPG | PT Triputra Agro Persada Tbk | 1355 | 4 | 75.0 | 27.41 | 2.145 | 5.138 | 8.71 | -2.2 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TAPG__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2183 | 0 |  |  |  | -0.891 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MYOR__1d` |
| IDX:CMRY | PT Cisarua Mountain Dairy Tbk | 1194 | 0 |  |  |  | 0.299 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CMRY__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2183 | 2 | 0.0 | 0.00 | -1.001 | -0.350 | -1.95 | -2.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2182 | 2 | 0.0 | 0.00 | -0.634 |  | -1.06 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2183 | 1 | 0.0 | 0.00 | -1.039 | 0.177 | -1.04 | -1.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MEDC__1d` |
| IDX:GOTO | PT GoTo Gojek Tokopedia Tbk | 1108 | 1 | 0.0 | 0.00 | -0.300 |  | -0.30 | -0.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GOTO__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 2183 | 0 |  |  |  | 5.004 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TBIG__1d` |
| IDX:BELI | PT Global Digital Niaga Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BELI__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 2183 | 1 | 0.0 | 0.00 | -0.484 |  | -0.48 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2183 | 1 | 0.0 | 0.00 | -1.087 | -0.746 | -0.98 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2183 | 1 | 0.0 | 0.00 | -1.057 |  | -1.05 | -1.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2183 | 9 | 22.2 | 3.03 | 1.180 | -1.039 | 10.62 | -2.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PTRO__1d` |
| IDX:FAPA | PT FAP Agri Tbk | 1422 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FAPA__1d` |
| IDX:TINS | PT TIMAH Tbk | 2182 | 3 | 33.3 | 0.84 | -0.082 | -0.143 | -0.24 | -1.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 2183 | 3 | 33.3 | 0.14 | -0.161 |  | -0.48 | -1.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 2182 | 0 |  |  |  | -0.562 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2183 | 2 | 50.0 | 1.18 | 0.157 | 0.206 | 0.29 | -3.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ENRG__1d` |
| IDX:MTEL | PT Dayamitra Telekomunikasi Tbk. | 1204 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MTEL__1d` |
| IDX:JARR | PT Jhonlin Agro Raya Tbk | 1035 | 3 | 66.7 | 1.73 | 0.052 | -0.241 | 0.16 | -1.3 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JARR__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2182 | 1 | 100.0 |  | 6.812 | -0.551 | 6.76 | -1.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ULTJ__1d` |
| IDX:ARCI | PT Archi Indonesia Tbk | 1305 | 3 | 66.7 | 8.65 | 2.186 |  | 6.58 | -2.9 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ARCI__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 2183 | 3 | 33.3 | 3.90 | 0.264 | 1.274 | 0.79 | -3.3 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MIKA__1d` |
| IDX:LIFE | PT MSIG Life Insurance Indonesia Tbk | 1787 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LIFE__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2182 | 1 | 0.0 | 0.00 | -1.057 |  | -1.04 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JSMR__1d` |
| IDX:MDIY | PT Daya Intiguna Yasa Tbk | 459 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MDIY__1d` |
| IDX:AVIA | PT Avia Avian Tbk | 1192 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AVIA__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2183 | 3 | 33.3 | 0.09 | -0.510 |  | -1.52 | -2.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 2183 | 1 | 0.0 | 0.00 | -0.795 |  | -0.78 | -0.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMAR__1d` |
| IDX:VKTR | PT VKTR Teknologi Mobilitas Tbk | 822 | 1 | 0.0 | 0.00 | -0.623 |  | -0.61 | -0.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-VKTR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2182 | 1 | 100.0 |  | 0.738 | -0.671 | 0.74 | -1.7 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MAPI__1d` |
| IDX:MAPA | PT Map Aktif Adiperkasa Tbk | 2050 | 0 |  |  |  | 1.056 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MAPA__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 2183 | 3 | 0.0 | 0.00 | -0.560 |  | -1.67 | -1.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 2183 | 2 | 0.0 | 0.00 | -0.751 | 3.579 | -1.49 | -1.6 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2183 | 3 | 0.0 | 0.00 | -0.655 | 1.184 | -1.94 | -1.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JPFA__1d` |
| IDX:NSSS | PT Nusantara Sawit Sejahtera Tbk | 881 | 2 | 0.0 | 0.00 | -0.429 | 1.834 | -0.84 | -0.8 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NSSS__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2182 | 2 | 0.0 | 0.00 | -1.500 | 0.195 | -2.95 | -3.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBTN__1d` |
| IDX:CBDK | PT Bangun Kosambi Sukses Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CBDK__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2183 | 1 | 0.0 | 0.00 | -1.096 |  | -1.08 | -1.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MLBI__1d` |
| IDX:SOHO | PT Soho Global Health Tbk | 1498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SOHO__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 2182 | 5 | 20.0 | 3.52 | 0.452 | -0.923 | 2.23 | -3.5 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 2182 | 1 | 100.0 |  | 7.182 |  | 4.98 | -1.4 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BSSR__1d` |
| IDX:MCOL | PT Prima Andalan Mandiri Tbk | 1257 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MCOL__1d` |
| IDX:MGLV | PT NexAI Digital Infrastruktur Tbk | 1319 | 1 | 100.0 |  | 2.734 |  | 2.60 | -2.0 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MGLV__1d` |
| IDX:CMNT | PT Cemindo Gemilang Tbk | 1256 | 0 |  |  |  | -1.062 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CMNT__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 2183 | 2 | 0.0 | 0.00 | -1.043 |  | -2.06 | -2.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BNII__1d` |
| IDX:CARE | PT Metro Healthcare Indonesia Tbk | 1613 | 2 | 100.0 |  | 4.494 | 0.558 | 9.01 | -1.6 | 5/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CARE__1d` |
| IDX:SINI | PT Singaraja Putra Tbk | 1699 | 1 | 100.0 |  | 0.539 |  | 0.50 | -1.4 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SINI__1d` |
| IDX:SUPA | PT Super Bank Indonesia Tbk | 225 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SUPA__1d` |
| IDX:PACK | PT Abadi Nusantara Hijau Investama Tbk | 903 | 0 |  |  |  | 2.631 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PACK__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 2183 | 1 | 0.0 | 0.00 | -0.422 | -0.621 | -0.42 | -1.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BFIN__1d` |
| IDX:ALII | PT Ancara Logistics Indonesia Tbk | 664 | 1 | 0.0 | 0.00 | -0.231 | 2.058 | -0.23 | -0.3 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ALII__1d` |
| IDX:BNBR | PT Bakrie & Brothers Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BNBR__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 2183 | 2 | 0.0 | 0.00 | -1.037 |  | -2.02 | -2.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CITA__1d` |
| IDX:STAA | PT Sumber Tani Agung Resources Tbk | 1130 | 2 | 50.0 | 5.97 | 2.040 |  | 4.01 | -3.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-STAA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2182 | 4 | 25.0 | 0.86 | -0.064 |  | -0.27 | -2.5 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMGR__1d` |
| IDX:BBSI | PT Krom Bank Indonesia Tbk | 1499 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBSI__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 2182 | 2 | 0.0 | 0.00 | -2.520 |  | -4.68 | -5.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FORU__1d` |
| IDX:BUKA | PT Bukalapak.com Tbk. | 1277 | 2 | 0.0 | 0.00 | -0.668 |  | -1.33 | -1.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BUKA__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 2182 | 1 | 100.0 |  | 0.192 | 2.520 | 0.18 | -0.9 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 2182 | 5 | 40.0 | 1.82 | 0.347 |  | 1.71 | -3.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PSAB__1d` |
| IDX:PRAY | PT Famon Awal Bros Sedaya Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PRAY__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 2183 | 0 |  |  |  | -0.994 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2183 | 1 | 0.0 | 0.00 | -0.907 |  | -0.91 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TSPC__1d` |
| IDX:YUPI | PT Yupi Indo Jelly Gum Tbk | 398 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-YUPI__1d` |
| IDX:GOOD | PT Garudafood Putra Putri Jaya Tbk | 1981 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GOOD__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 2183 | 4 | 75.0 | 57.84 | 1.935 | -1.068 | 7.90 | -2.2 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2183 | 9 | 22.2 | 0.86 | -0.053 |  | -0.54 | -3.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMSM__1d` |
| IDX:SGER | PT Sumber Global Energy Tbk | 1516 | 1 | 100.0 |  | 2.781 |  | 2.77 | -2.2 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SGER__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2182 | 1 | 0.0 | 0.00 | -1.048 |  | -1.04 | -1.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 2182 | 2 | 0.0 | 0.00 | -1.047 |  | -2.08 | -2.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 2182 | 3 | 33.3 | 0.63 | -0.119 |  | -0.34 | -1.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 2182 | 2 | 50.0 | 0.27 | -0.376 | 0.548 | -0.75 | -1.6 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 2183 | 0 |  |  |  | 4.919 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2183 | 3 | 33.3 | 0.28 | -0.291 | 2.153 | -0.88 | -1.7 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 2183 | 1 | 100.0 |  | 0.490 |  | 0.48 | -1.1 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2183 | 2 | 100.0 |  | 0.755 | -0.623 | 1.50 | -2.1 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2183 | 1 | 100.0 |  | 4.510 | 0.642 | 4.36 | -4.2 | 5/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PKPK__1d` |
| IDX:BTPS | PT Bank BTPN Syariah Tbk | 2090 | 2 | 0.0 | 0.00 | -0.849 |  | -1.67 | -1.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BTPS__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 2183 | 1 | 0.0 | 0.00 | -0.922 | -0.397 | -0.92 | -1.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 2182 | 1 | 0.0 | 0.00 | -0.807 |  | -0.81 | -0.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BJBR__1d` |
| IDX:NATO | PT Olympus Strategic Indonesia Tbk | 1908 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NATO__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 2182 | 0 |  |  |  | -0.891 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BJTM__1d` |
| IDX:CLAY | PT Citra Putra Realty Tbk | 1908 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CLAY__1d` |
| IDX:RISE | PT Jaya Sukses Makmur Sentosa Tbk | 2048 | 1 | 0.0 | 0.00 | -1.153 |  | -1.10 | -1.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RISE__1d` |
| IDX:HEAL | PT Medikaloka Hermina Tbk | 2085 | 1 | 0.0 | 0.00 | -0.661 |  | -0.66 | -0.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HEAL__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 2183 | 0 |  |  |  | 14.422 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ARTO__1d` |
| IDX:RLCO | PT Abadi Lestari Indonesia Tbk | 232 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RLCO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2182 | 2 | 50.0 | 6.38 | 2.483 |  | 5.09 | -1.4 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 2182 | 1 | 0.0 | 0.00 | -0.528 | -0.435 | -0.47 | -0.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 2183 | 4 | 25.0 | 0.27 | -0.384 |  | -1.53 | -3.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BKSL__1d` |
| IDX:TLDN | PT Teladan Prima Agro Tbk | 1107 | 2 | 50.0 | 4.93 | 0.254 |  | 0.51 | -1.8 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TLDN__1d` |
| IDX:TCPI | PT Transcoal Pacific Tbk | 2048 | 1 | 100.0 |  | 0.905 |  | 0.87 | -1.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TCPI__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TFCO__1d` |
| IDX:RMKE | PT RMK Energy Tbk | 1193 | 0 |  |  |  | -0.341 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RMKE__1d` |
| IDX:TMAS | PT Temas Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2183 | 1 | 100.0 |  | 0.057 |  | 0.06 | -1.9 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBKP__1d` |
| IDX:VICI | PT Victoria Care Indonesia Tbk | 1430 | 1 | 0.0 | 0.00 | -0.238 |  | -0.23 | -0.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-VICI__1d` |
| IDX:POLU | PT Golden Flower Tbk | 1796 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-POLU__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -0.607 | -0.572 | -0.60 | -0.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ACES__1d` |
| IDX:HRTA | PT Hartadinata Abadi Tbk | 2182 | 4 | 25.0 | 2.53 | 1.026 | 0.151 | 3.96 | -4.2 | 5/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HRTA__1d` |
| IDX:MSIN | PT MNC Digital Entertainment Tbk | 2068 | 0 |  |  |  | 25.480 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MSIN__1d` |
| IDX:RATU | PT Raharja Energi Cepu Tbk | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RATU__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-YULE__1d` |
| IDX:CNMA | PT Nusantara Sejahtera Raya Tbk | 794 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CNMA__1d` |
| IDX:COIN | PT Indokripto Koin Semesta Tbk | 338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-COIN__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 2183 | 2 | 50.0 | 0.19 | -0.410 |  | -0.82 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 2183 | 1 | 100.0 |  | 0.338 |  | 0.34 | -0.9 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2183 | 0 |  |  |  | 2.863 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2183 | 0 |  |  |  | 0.219 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 2182 | 3 | 66.7 | 4.70 | 1.277 |  | 3.78 | -3.9 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MBSS__1d` |
| IDX:GMFI | PT Garuda Maintenance Facility Aero Asia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GMFI__1d` |
| IDX:DMND | PT Diamond Food Indonesia Tbk | 1650 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DMND__1d` |
| IDX:FORE | PT Fore Kopi Indonesia Tbk | 391 | 1 | 0.0 | 0.00 | -0.987 |  | -0.99 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FORE__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2182 | 3 | 33.3 | 0.77 | -0.135 |  | -0.43 | -2.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SSIA__1d` |
| IDX:WIFI | PT Solusi Sinergi Digital Tbk | 1423 | 4 | 25.0 | 2.40 | 0.175 | 2.852 | 0.67 | -2.5 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WIFI__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 2183 | 1 | 0.0 | 0.00 | -1.018 |  | -1.00 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-APIC__1d` |
| IDX:OMED | PT Jayamas Medica Industri Tbk | 968 | 1 | 100.0 |  | 0.215 |  | 0.21 | -1.0 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-OMED__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2183 | 0 |  |  |  | -1.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMRA__1d` |
| IDX:PBID | PT Panca Budi Idaman Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PBID__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 2182 | 1 | 100.0 |  | 0.151 |  | 0.15 | -1.5 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TRIM__1d` |
| IDX:CYBR | PT ITSEC Asia Tbk | 790 | 1 | 0.0 | 0.00 | -1.030 | 1.189 | -1.03 | -1.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CYBR__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2182 | 2 | 0.0 | 0.00 | -0.512 |  | -1.02 | -1.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TGKA__1d` |
| IDX:DRMA | PT Dharma Polimetal Tbk | 1184 | 0 |  |  |  | 0.154 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DRMA__1d` |
| IDX:TUGU | PT Asuransi Tugu Pratama Indonesia Tbk | 2078 | 2 | 50.0 | 1.40 | 0.214 | -0.589 | 0.42 | -3.5 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TUGU__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 2182 | 2 | 100.0 |  | 3.639 |  | 3.85 | -2.9 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2182 | 4 | 75.0 | 4.38 | 0.927 |  | 3.72 | -2.3 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TOTL__1d` |
| IDX:INET | PT Sinergi Inti Andalan Prima Tbk | 801 | 2 | 0.0 | 0.00 | -0.125 | 4.777 | -0.25 | -0.2 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INET__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 2183 | 1 | 0.0 | 0.00 | -0.756 |  | -0.75 | -0.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MAYA__1d` |
| IDX:SURE | PT Super Energy Tbk | 1984 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SURE__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2182 | 2 | 50.0 | 0.11 | -0.463 | -1.028 | -0.93 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-UNSP__1d` |
| IDX:BPII | PT Batavia Prosperindo Internasional Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BPII__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 2183 | 3 | 33.3 | 0.09 | -0.378 | -0.537 | -1.13 | -2.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CASS__1d` |
| IDX:GGRP | PT Gunung Raja Paksi Tbk | 1735 | 1 | 0.0 | 0.00 | -1.018 |  | -1.01 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GGRP__1d` |
| IDX:ELPI | PT Pelayaran Nasional Ekalya Purnamasari Tbk | 1033 | 1 | 100.0 |  | 6.248 | 1.451 | 6.17 | -3.1 | 5/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ELPI__1d` |
| IDX:HATM | PT Habco Trans Maritima Tbk | 1042 | 1 | 100.0 |  | 0.444 |  | 0.44 | -1.7 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HATM__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 2183 | 2 | 50.0 | 0.89 | -0.028 | 3.429 | -0.06 | -3.9 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BULL__1d` |
| IDX:ARKO | PT Arkora Hydro Tbk | 1054 | 2 | 50.0 | 0.06 | -0.307 | -0.109 | -0.59 | -0.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ARKO__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 2183 | 1 | 100.0 |  | 0.294 |  | 0.29 | -1.4 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 2182 | 2 | 50.0 | 5.72 | 0.126 |  | 0.25 | -1.5 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 2182 | 1 | 100.0 |  | 0.327 | -0.704 | 0.33 | -1.0 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BIRD__1d` |
| IDX:MKAP | PT Multikarya Asia Pasifik Raya Tbk | 663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MKAP__1d` |
| IDX:SMIL | PT Sarana Mitra Luas Tbk | 845 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMIL__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2182 | 0 |  |  |  | -1.045 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ARNA__1d` |
| IDX:MSTI | PT Mastersystem Infotama Tbk | 726 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MSTI__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ARGO__1d` |
| IDX:MASB | PT Bank Multiarta Sentosa Tbk | 1303 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MASB__1d` |
| IDX:MARK | PT Mark Dynamics Indonesia Tbk | 2182 | 2 | 50.0 | 22.24 | 0.881 | 0.388 | 1.75 | -1.2 | 5/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MARK__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PALM__1d` |
| IDX:PSGO | PT Palma Serasih Tbk | 1688 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PSGO__1d` |
| IDX:BEEF | PT Estika Tata Tiara Tbk | 1915 | 4 | 50.0 | 2.84 | 0.629 |  | 2.49 | -4.2 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BEEF__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2182 | 3 | 33.3 | 5.37 | 2.013 |  | 5.94 | -1.7 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2183 | 1 | 0.0 | 0.00 | -0.680 | -0.450 | -0.68 | -0.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JTPE__1d` |
| IDX:AMAR | PT Bank Amar Indonesia Tbk | 1659 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AMAR__1d` |
| IDX:DAAZ | PT Daaz Bara Lestari Tbk | 486 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DAAZ__1d` |
| IDX:CBUT | PT Citra Borneo Utama Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CBUT__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2183 | 1 | 100.0 |  | 1.063 |  | 1.06 | -1.5 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LPLI__1d` |
| IDX:KEJU | PT Mulia Boga Raya Tbk | 1688 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KEJU__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 2182 | 3 | 33.3 | 0.04 | -0.660 | 1.354 | -1.97 | -2.5 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 2182 | 3 | 0.0 | 0.00 | -0.516 | 1.791 | -1.52 | -2.4 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WIIM__1d` |
| IDX:FILM | PT.MD Entertainment Tbk | 2026 | 1 | 0.0 | 0.00 | -0.805 | 0.322 | -0.76 | -0.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FILM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2182 | 3 | 33.3 | 0.04 | -0.409 |  | -1.22 | -1.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2183 | 5 | 40.0 | 0.27 | -0.357 |  | -1.78 | -3.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NOBU__1d` |
| IDX:KEEN | PT Kencana Energi Lestari Tbk | 1748 | 2 | 50.0 | 0.64 | -0.182 | -0.665 | -0.37 | -3.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KEEN__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 2182 | 3 | 33.3 | 7.83 | 0.975 |  | 2.89 | -3.1 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TOBA__1d` |
| IDX:ROCK | PT Rockfields Properti Indonesia Tbk. | 1496 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ROCK__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 2182 | 2 | 50.0 | 0.84 | -0.078 |  | -0.17 | -1.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 2183 | 0 |  |  |  | 0.264 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 2182 | 1 | 0.0 | 0.00 | -0.681 | -1.031 | -0.68 | -1.5 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SOCI__1d` |
| IDX:MDLA | PT Medela Potentia Tbk | 390 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MDLA__1d` |
| IDX:SAMF | PT Saraswanti Anugerah Makmur, Tbk | 1602 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SAMF__1d` |
| IDX:SFAN | PT Surya Fajar Capital Tbk | 1800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SFAN__1d` |
| IDX:PNGO | PT AEP Pinago Plantations Tbk | 1504 | 1 | 0.0 | 0.00 | -0.073 |  | -0.07 | -1.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PNGO__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 2182 | 3 | 33.3 | 0.24 | -0.521 |  | -1.56 | -2.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TOTO__1d` |
| IDX:UANG | PT Pakuan Tbk | 1540 | 1 | 100.0 |  | 0.546 |  | 0.51 | -1.8 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-UANG__1d` |
| IDX:PORT | PT Nusantara Pelabuhan Handal Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PORT__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2183 | 1 | 100.0 |  | 2.125 |  | 2.12 | -2.1 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 2183 | 6 | 16.7 | 0.10 | -0.421 |  | -2.50 | -5.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PSKT__1d` |
| IDX:MAPB | PT Map Boga Adiperkasa Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MAPB__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2182 | 2 | 0.0 | 0.00 | -0.316 |  | -0.63 | -0.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 2183 | 2 | 50.0 | 0.70 | -0.078 | 2.326 | -0.16 | -1.6 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 2182 | 3 | 33.3 | 0.77 | -0.137 | 2.446 | -0.43 | -3.5 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SDRA__1d` |
| IDX:MGRO | PT Mahkota Group Tbk | 2044 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MGRO__1d` |
| IDX:GOLF | PT Intra Golflink Resorts Tbk | 575 | 0 |  |  |  | 0.006 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GOLF__1d` |
| IDX:BANK | PT Bank Aladin Syariah Tbk | 1402 | 1 | 0.0 | 0.00 | -0.934 |  | -0.93 | -0.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BANK__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MBAP__1d` |
| IDX:BESS | PT Batulicin Nusantara Maritim Tbk | 1617 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BESS__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2183 | 1 | 0.0 | 0.00 | -1.083 | 1.410 | -1.08 | -2.2 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RALS__1d` |
| IDX:NICL | PT PAM Mineral Tbk | 1296 | 1 | 0.0 | 0.00 | -0.661 | -0.231 | -0.65 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NICL__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 2183 | 2 | 0.0 | 0.00 | -0.264 | 1.007 | -0.53 | -2.2 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2183 | 1 | 100.0 |  | 0.049 |  | 0.05 | -0.5 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 2182 | 0 |  |  |  | -0.960 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BLTZ__1d` |
| IDX:SKRN | PT Superkrane Mitra Utama Tbk | 1980 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SKRN__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 2183 | 0 |  |  |  | -1.233 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2183 | 1 | 0.0 | 0.00 | -1.110 |  | -1.10 | -1.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 2182 | 2 | 0.0 | 0.00 | -0.256 |  | -0.51 | -0.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 2183 | 0 |  |  |  | 1.636 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-VICO__1d` |
| IDX:MAHA | PT Mandiri Herindo Adiperkasa Tbk | 800 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MAHA__1d` |
| IDX:AYAM | PT Janu Putra Sejahtera Tbk. | 710 | 1 | 100.0 |  | 0.027 | 1.188 | 0.03 | -1.6 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AYAM__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BRAM__1d` |
| IDX:EURO | PT Estee Gold Feet Tbk | 1033 | 1 | 0.0 | 0.00 | -0.635 |  | -0.62 | -0.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-EURO__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CPRO__1d` |
| IDX:MSJA | PT Multi Spunindo Jaya Tbk | 684 | 1 | 100.0 |  | 5.901 |  | 5.88 | -3.9 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MSJA__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 2183 | 1 | 100.0 |  | 4.111 |  | 4.11 | -2.5 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 2183 | 2 | 50.0 | 2.30 | 0.228 |  | 0.45 | -2.3 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2182 | 0 |  |  |  | 4.517 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2183 | 1 | 0.0 | 0.00 | -0.586 |  | -0.58 | -0.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASRI__1d` |
| IDX:IPCC | PT Indonesia Kendaraan Terminal Tbk | 2047 | 4 | 0.0 | 0.00 | -0.325 | -1.041 | -1.29 | -2.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IPCC__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 2183 | 1 | 0.0 | 0.00 | -1.038 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BOLT__1d` |
| IDX:PBSA | PT Paramita Bangun Sarana Tbk | 2183 | 1 | 0.0 | 0.00 | -0.034 |  | -0.03 | -0.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PBSA__1d` |
| IDX:IFII | PT Indonesia Fibreboard Industry Tbk | 1677 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IFII__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DVLA__1d` |
| IDX:KMTR | PT Kirana Megatara Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KMTR__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BACA__1d` |
| IDX:DGWG | PT Delta Giri Wacana Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DGWG__1d` |
| IDX:TEBE | PT Dana Brata Luhur Tbk | 1693 | 5 | 40.0 | 6.71 | 1.359 |  | 6.76 | -5.3 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TEBE__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 2182 | 2 | 0.0 | 0.00 | -0.546 |  | -1.09 | -2.5 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JAWA__1d` |
| IDX:CBRE | PT Cakra Buana Resources Energi Tbk | 924 | 3 | 66.7 | 0.04 | -0.061 |  | -0.18 | -0.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CBRE__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 2183 | 1 | 100.0 |  | 0.073 |  | 0.07 | -0.8 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 2182 | 1 | 100.0 |  | 0.302 | 0.462 | 0.30 | -0.5 | 5/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MMLP__1d` |
| IDX:BMHS | PT Bundamedik Tbk | 1299 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BMHS__1d` |
| IDX:PSSI | PT IMC Pelita Logistik Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PSSI__1d` |
| IDX:DOOH | PT Era Media Sejahtera Tbk | 849 | 0 |  |  |  | -0.947 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DOOH__1d` |
| IDX:BLES | PT Superior Prima Sukses Tbk | 575 | 1 | 0.0 | 0.00 | -1.031 |  | -1.03 | -1.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BLES__1d` |
| IDX:BISI | PT BISI International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BISI__1d` |
| IDX:VISI | PT Satu Visi Putra Tbk | 653 | 1 | 100.0 |  | 0.228 |  | 0.22 | -1.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-VISI__1d` |
| IDX:MTMH | PT Murni Sadar Tbk | 1102 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MTMH__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CTBN__1d` |
| IDX:SPTO | PT Surya Pertiwi Tbk | 2087 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SPTO__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INDR__1d` |
| IDX:PMJS | PT Putra Mandiri Jembar Tbk | 1671 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PMJS__1d` |
| IDX:NICK | PT Charnic Capital Tbk | 2094 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NICK__1d` |
| IDX:UCID | PT Uni-Charm Indonesia Tbk | 1669 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-UCID__1d` |
| IDX:MMIX | PT Multi Medika Internasional Tbk | 948 | 0 |  |  |  | 1.756 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MMIX__1d` |
| IDX:IFSH | PT Ifishdeco Tbk | 1680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IFSH__1d` |
| IDX:MERK | PT Merck Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 2183 | 0 |  |  |  | -0.128 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IMJS__1d` |
| IDX:ERAL | PT Sinar Eka Selaras Tbk | 790 | 0 |  |  |  | -0.072 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ERAL__1d` |
| IDX:SUNI | PT Sunindo Pratama Tbk | 924 | 0 |  |  |  | 0.003 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SUNI__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2183 | 2 | 0.0 | 0.00 | -0.369 |  | -0.74 | -2.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BKSW__1d` |
| IDX:KETR | PT Ketrosden Triasmitra | 966 | 3 | 33.3 | 0.16 | -0.190 | 3.240 | -0.57 | -1.6 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KETR__1d` |
| IDX:HUMI | PT Humpuss Maritim Internasional Tbk | 789 | 1 | 0.0 | 0.00 | -0.029 |  | -0.03 | -0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HUMI__1d` |
| IDX:NICE | PT Adhi Kartiko Pratama Tbk | 685 | 0 |  |  |  | -1.035 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NICE__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 2182 | 2 | 50.0 | 19.81 | 3.410 | 0.293 | 6.77 | -1.1 | 5/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PYFA__1d` |
| IDX:MINA | PT Sanurhasta Mitra Tbk | 2182 | 2 | 0.0 | 0.00 | -0.098 |  | -0.20 | -1.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MINA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 2183 | 1 | 0.0 | 0.00 | -0.246 |  | -0.25 | -0.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 2183 | 0 |  |  |  | -1.017 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PNBS__1d` |
| IDX:DWGL | PT Dwi Guna Laksana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DWGL__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DLTA__1d` |
| IDX:AGAR | PT Asia Sejahtera Mina Tbk | 1683 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AGAR__1d` |
| IDX:MKTR | PT Menthobi Karyatama Raya Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MKTR__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 2183 | 1 | 0.0 | 0.00 | -1.418 |  | -1.42 | -1.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FAST__1d` |
| IDX:CSRA | PT Cisadane Sawit Raya Tbk | 1659 | 2 | 100.0 |  | 0.254 |  | 0.50 | -1.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CSRA__1d` |
| IDX:DEPO | PT Caturkarda Depo Bangunan Tbk | 1201 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DEPO__1d` |
| IDX:RONY | PT Aracord Nusantara Group Tbk | 1595 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RONY__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.075 |  | -1.08 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CFIN__1d` |
| IDX:IPCM | PT Jasa Armada Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -1.055 |  | -1.05 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IPCM__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2183 | 3 | 66.7 | 20.87 | 1.040 | -0.301 | 3.13 | -2.4 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 2183 | 3 | 33.3 | 1.39 | 0.126 |  | 0.37 | -1.8 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ACST__1d` |
| IDX:NEST | PT Esta Indonesia Tbk | 552 | 1 | 0.0 | 0.00 | -1.318 |  | -1.31 | -2.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NEST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KBLI__1d` |
| IDX:POLI | PT Pollux Hotels Group Tbk | 1914 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-POLI__1d` |
| IDX:CARS | PT Industri dan Perdagangan Bintraco Dharma Tbk | 2182 | 2 | 0.0 | 0.00 | -0.839 | -0.308 | -1.67 | -2.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CARS__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 2183 | 1 | 0.0 | 0.00 | -1.021 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 2183 | 3 | 66.7 | 0.08 | -0.317 |  | -0.94 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 2182 | 2 | 0.0 | 0.00 | -0.944 |  | -1.87 | -1.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 2183 | 2 | 50.0 | 1.68 | 0.256 |  | 0.51 | -2.5 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PTSN__1d` |
| IDX:ASLI | PT Asri Karya Lestari Tbk | 687 | 3 | 66.7 | 4.77 | 0.230 |  | 0.69 | -0.9 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASLI__1d` |
| IDX:IRSX | PT Folago Global Nusantara Tbk | 904 | 2 | 0.0 | 0.00 | -0.099 |  | -0.20 | -0.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IRSX__1d` |
| IDX:DATA | PT Remala Abadi Tbk | 613 | 0 |  |  |  | 6.551 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DATA__1d` |
| IDX:TRGU | PT Cerestar Indonesia Tbk | 1054 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TRGU__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SIPD__1d` |
| IDX:NETV | PT MDTV Media Technologies Tbk | 1158 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NETV__1d` |
| IDX:NFCX | PT NFC Indonesia Tbk | 2044 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NFCX__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 2183 | 3 | 33.3 | 0.12 | -0.337 |  | -1.01 | -2.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2182 | 0 |  |  |  | -1.023 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DILD__1d` |
| IDX:GTSI | PT GTS Internasional Tbk | 1256 | 2 | 50.0 | 3.79 | 0.038 |  | 0.08 | -0.0 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GTSI__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 2182 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2182 | 0 |  |  |  | -1.033 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BMTR__1d` |
| IDX:BLOG | PT Trimitra Trans Persada Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BLOG__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 2183 | 3 | 33.3 | 0.13 | -0.325 |  | -0.97 | -2.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-OASA__1d` |
| IDX:COCO | PT Wahana Interfood Nusantara Tbk | 1866 | 2 | 0.0 | 0.00 | -1.076 |  | -2.13 | -2.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-COCO__1d` |
| IDX:ARTA | PT Arthavest Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ARTA__1d` |
| IDX:PSAT | PT Pancaran Samudera Transport Tbk | 339 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PSAT__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 2182 | 1 | 100.0 |  | 0.726 |  | 0.73 | -0.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 2182 | 1 | 100.0 |  | 0.688 | -0.847 | 0.69 | -1.8 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 2183 | 2 | 0.0 | 0.00 | -0.257 |  | -0.51 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 2182 | 1 | 0.0 | 0.00 | -1.029 | -1.047 | -1.03 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BEST__1d` |
| IDX:RSGK | PT Kedoya Adyaraya Tbk | 1256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RSGK__1d` |
| IDX:WOOD | PT Integra Indocabinet Tbk | 2182 | 2 | 50.0 | 0.35 | -0.335 | 3.276 | -0.67 | -1.9 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WOOD__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WOMF__1d` |
| IDX:MINE | PT SINAR TERANG MANDIRI Tbk | 409 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MINE__1d` |
| IDX:PDPP | PT Primadaya Plastisindo Tbk | 967 | 0 |  |  |  | -0.517 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PDPP__1d` |
| IDX:STRK | PT Lovina Beach Brewery Tbk | 747 | 1 | 0.0 | 0.00 | -1.024 | -1.076 | -1.02 | -1.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-STRK__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2182 | 0 |  |  |  | -0.889 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BUDI__1d` |
| IDX:BUAH | PT Segar Kumala Indonesia Tbk | 1032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BUAH__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2182 | 1 | 0.0 | 0.00 | -0.563 | -0.686 | -0.56 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DOID__1d` |
| IDX:TRIN | PT Perintis Triniti Properti Tbk | 1655 | 2 | 50.0 | 1.13 | 0.038 |  | 0.08 | -0.6 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TRIN__1d` |
| IDX:GRIA | PT Ingria Pratama Capitalindo Tbk | 790 | 1 | 100.0 |  | 0.801 |  | 0.80 | -1.3 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GRIA__1d` |
| IDX:PTPW | PT Pratama Widya Tbk | 1638 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PTPW__1d` |
| IDX:LFLO | PT Imago Mulia Persada Tbk | 1358 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LFLO__1d` |
| IDX:DMMX | PT Digital Mediatama Maxima Tbk | 1713 | 2 | 0.0 | 0.00 | -0.663 |  | -1.32 | -1.5 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DMMX__1d` |
| IDX:BSBK | PT Wulandari Bangun Laksana Tbk | 968 | 1 | 0.0 | 0.00 | -1.021 | -1.018 | -1.02 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BSBK__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2183 | 4 | 25.0 | 0.50 | -0.218 |  | -0.88 | -2.5 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MLPL__1d` |
| IDX:RAAM | PT Tripar Multivision Plus Tbk | 849 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RAAM__1d` |
| IDX:HGII | PT Hero Global Investment Tbk | 448 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HGII__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 2182 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DGIK__1d` |
| IDX:GHON | PT Gihon Telekomunikasi Indonesia Tbk | 2112 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GHON__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2183 | 1 | 0.0 | 0.00 | -0.457 |  | -0.46 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MPPA__1d` |
| IDX:AXIO | PT Tera Data Indonusa Tbk | 1046 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AXIO__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 2182 | 2 | 100.0 |  | 0.706 |  | 1.42 | -1.8 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ELTY__1d` |
| IDX:TAMU | PT Pelayaran Tamarin Samudra Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TAMU__1d` |
| IDX:BLUE | PT Berkah Prima Perkasa Tbk | 1788 | 1 | 0.0 | 0.00 | -0.203 |  | -0.20 | -0.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BLUE__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 2183 | 1 | 0.0 | 0.00 | -1.027 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MGNA__1d` |
| IDX:BOLA | PT Bali Bintang Sejahtera Tbk | 1802 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BOLA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 2183 | 2 | 0.0 | 0.00 | -0.663 |  | -1.32 | -1.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 2182 | 0 |  |  |  | -0.558 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GDST__1d` |
| IDX:GULA | PT Aman Agrindo Tbk | 1036 | 1 | 0.0 | 0.00 | -0.196 | -1.043 | -0.19 | -0.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GULA__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TBMS__1d` |
| IDX:CAMP | PT Campina Ice Cream Industry, Tbk. | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CAMP__1d` |
| IDX:SPMA | PT Suparma Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SPMA__1d` |
| IDX:PGJO | PT Bahtera Bumi Raya Tbk | 1652 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PGJO__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 2183 | 1 | 0.0 | 0.00 | -0.720 |  | -0.72 | -0.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MITI__1d` |
| IDX:FUTR | PT Futura Energi Global Tbk | 890 | 3 | 0.0 | 0.00 | -0.267 |  | -0.80 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FUTR__1d` |
| IDX:KSIX | PT Kentanix Supra International Tbk | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KSIX__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 2183 | 2 | 50.0 | 0.02 | -0.093 |  | -0.18 | -0.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GMTD__1d` |
| IDX:MOLI | PT Madusari Murni Indah Tbk | 2009 | 1 | 0.0 | 0.00 | -0.402 |  | -0.40 | -2.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MOLI__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2183 | 0 |  |  |  | -0.644 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ADMG__1d` |
| IDX:AMOR | PT Ashmore Asset Management Indonesia Tbk | 1432 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AMOR__1d` |
| IDX:IPTV | PT MNC Vision Networks Tbk | 1788 | 1 | 0.0 | 0.00 | -0.428 |  | -0.43 | -0.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IPTV__1d` |
| IDX:AMAN | PT Makmur Berkah Amanda Tbk | 1613 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AMAN__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KDSI__1d` |
| IDX:PPRE | PT PP Presisi Tbk | 2183 | 3 | 33.3 | 0.89 | -0.015 |  | -0.05 | -1.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PPRE__1d` |
| IDX:MTWI | PT Malacca Trust Wuwungan Insurance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MTWI__1d` |
| IDX:URBN | PT Urban Jakarta Propertindo Tbk. | 1937 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-URBN__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 2183 | 2 | 50.0 | 9.12 | 0.951 |  | 1.90 | -1.9 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2182 | 2 | 0.0 | 0.00 | -0.053 |  | -0.11 | -0.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PJAA__1d` |
| IDX:KOTA | PT DMS Propertindo Tbk | 1787 | 2 | 50.0 | 3.60 | 0.109 |  | 0.22 | -2.2 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KOTA__1d` |
| IDX:WMPP | PT Widodo Makmur Perkasa Tbk | 1194 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WMPP__1d` |
| IDX:SOTS | PT Satria Mega Kencana Tbk | 1936 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SOTS__1d` |
| IDX:CITY | PT Natura City Developments Tbk | 1987 | 3 | 33.3 | 2.40 | 0.690 |  | 2.02 | -1.5 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CITY__1d` |
| IDX:RSCH | PT Charlie Hospital Semarang Tbk | 777 | 1 | 0.0 | 0.00 | -0.216 | -0.900 | -0.22 | -0.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RSCH__1d` |
| IDX:MPXL | PT MPX Logistics International Tbk | 848 | 1 | 0.0 | 0.00 | -0.668 |  | -0.67 | -1.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MPXL__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SHID__1d` |
| IDX:SOSS | PT Alsok Indonesia Services Tbk | 1961 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SOSS__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BPFI__1d` |
| IDX:INDO | PT Royalindo Investa Wijaya Tbk | 1657 | 3 | 33.3 | 1.08 | 0.040 |  | 0.11 | -1.9 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INDO__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IKBI__1d` |
| IDX:KING | PT Hoffmen Cleanindo Tbk | 897 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KING__1d` |
| IDX:ASLC | PT Autopedia Sukses Lestari Tbk | 1159 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASLC__1d` |
| IDX:ASPR | PT Asia Pramulia Tbk | 339 | 2 | 0.0 | 0.00 | -0.221 |  | -0.44 | -0.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASPR__1d` |
| IDX:CBPE | PT Citra Buana Prasida Tbk | 925 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CBPE__1d` |
| IDX:IBOS | PT Indo Boga Sukses Tbk | 1099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IBOS__1d` |
| IDX:ZONE | PT Mega Perintis Tbk | 1934 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ZONE__1d` |
| IDX:PEVE | PT. Penta Valent Tbk | 914 | 0 |  |  |  | -0.301 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PEVE__1d` |
| IDX:IRRA | PT Itama Ranoraya Tbk | 1717 | 0 |  |  |  | 9.227 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IRRA__1d` |
| IDX:BELL | PT Trisula Textile Industries Tbk | 2183 | 1 | 0.0 | 0.00 | -1.046 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BELL__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 2182 | 2 | 50.0 | 0.03 | -0.509 |  | -1.02 | -1.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WTON__1d` |
| IDX:VERN | PT Verona Indah Pictures Tbk | 510 | 1 | 0.0 | 0.00 | -1.501 |  | -1.50 | -2.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-VERN__1d` |
| IDX:ATAP | PT Trimitra Prawara Goldland Tbk | 1434 | 1 | 0.0 | 0.00 | -0.437 |  | -0.43 | -0.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ATAP__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 2183 | 1 | 0.0 | 0.00 | -0.358 |  | -0.36 | -0.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HDFA__1d` |
| IDX:GUNA | PT Gunanusa Eramandiri Tbk | 574 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GUNA__1d` |
| IDX:SMGA | PT Sumber Mineral Global Abadi Tbk | 670 | 0 |  |  |  | -1.027 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMGA__1d` |
| IDX:WMUU | PT Widodo Makmur Unggas Tbk | 1401 | 2 | 50.0 | 15.81 | 2.710 |  | 5.40 | -4.0 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WMUU__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-APEX__1d` |
| IDX:AREA | PT Dunia Virtual Online Tbk | 632 | 0 |  |  |  | -0.170 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AREA__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KONI__1d` |
| IDX:LABS | PT UBC Medical Indonesia Tbk | 573 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LABS__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 2183 | 2 | 50.0 | 5.08 | 1.075 |  | 2.14 | -3.8 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BTEK__1d` |
| IDX:BDKR | PT Berdikari Pondasi Perkasa Tbk | 886 | 0 |  |  |  | -1.043 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BDKR__1d` |
| IDX:DEWI | PT Dewi Shri Farmindo Tbk. | 1048 | 2 | 0.0 | 0.00 | -0.539 | 1.227 | -1.08 | -2.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DEWI__1d` |
| IDX:ASPI | PT Andalan Sakti Primaindo Tbk | 1632 | 1 | 100.0 |  | 0.136 |  | 0.13 | -1.4 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASPI__1d` |
| IDX:AWAN | PT Era Digital Media Tbk | 857 | 0 |  |  |  | -0.141 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AWAN__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 2183 | 1 | 0.0 | 0.00 | -0.269 |  | -0.27 | -0.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CLPI__1d` |
| IDX:SWID | PT Saraswanti Indoland Development Tbk | 1055 | 3 | 33.3 | 0.47 | -0.261 |  | -0.78 | -2.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SWID__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 2182 | 3 | 33.3 | 0.66 | -0.183 | -0.593 | -0.56 | -1.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BAJA__1d` |
| IDX:GTRA | PT Grahaprima Suksesmandiri Tbk | 869 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GTRA__1d` |
| IDX:UNIQ | PT Ulima Nitra Tbk | 1378 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-UNIQ__1d` |
| IDX:PZZA | PT Sarimelati Kencana Tbk | 2080 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PZZA__1d` |
| IDX:BABY | PT Multitrend Indo Tbk | 769 | 0 |  |  |  | -0.399 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BABY__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-YPAS__1d` |
| IDX:PMUI | PT Prima Multi Usaha Indonesia Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PMUI__1d` |
| IDX:WIRG | PT WIR ASIA Tbk | 1113 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WIRG__1d` |
| IDX:SMKL | PT Satyamitra Kemas Lestari Tbk | 1785 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMKL__1d` |
| IDX:SEMA | PT Semacom Integrated Tbk | 1170 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SEMA__1d` |
| IDX:LIVE | PT Homeco Victoria Makmur Tbk | 663 | 0 |  |  |  | -0.758 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LIVE__1d` |
| IDX:MDKI | PT Emdeki Utama Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MDKI__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 2182 | 1 | 0.0 | 0.00 | -0.095 |  | -0.09 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2182 | 3 | 0.0 | 0.00 | -0.419 |  | -1.25 | -1.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BIPP__1d` |
| IDX:PRIM | PT Royal Prima Tbk | 2084 | 3 | 33.3 | 0.01 | -0.679 | 1.060 | -2.03 | -2.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PRIM__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 2182 | 2 | 0.0 | 0.00 | -0.783 |  | -1.56 | -1.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-VIVA__1d` |
| IDX:GLVA | PT Galva Technologies Tbk | 1668 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GLVA__1d` |
| IDX:FOLK | PT Multi Garam Utama Tbk | 791 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FOLK__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 2182 | 1 | 0.0 | 0.00 | -0.424 |  | -0.42 | -1.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PEGE__1d` |
| IDX:CHIP | PT Pelita Teknologi Global Tbk | 903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CHIP__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GDYR__1d` |
| IDX:CHEK | PT Diastika Biotekindo Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CHEK__1d` |
| IDX:IDEA | PT Idea Indonesia Akademi Tbk | 1255 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IDEA__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 2182 | 2 | 50.0 | 0.87 | -0.026 |  | -0.05 | -1.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 2182 | 1 | 0.0 | 0.00 | -1.031 |  | -1.03 | -1.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MDLN__1d` |
| IDX:KMDS | PT Kurniamitra Duta Sentosa, Tbk | 1499 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KMDS__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BAYU__1d` |
| IDX:HAIS | PT Hasnur Internasional Shipping Tbk | 1261 | 0 |  |  |  | 0.105 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HAIS__1d` |
| IDX:HYGN | PT Ecocare Indo Pasifik Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HYGN__1d` |
| IDX:UNTD | PT Terang Dunia Internusa Tbk | 664 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-UNTD__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 2182 | 4 | 25.0 | 0.02 | -0.146 | -1.086 | -0.58 | -0.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LEAD__1d` |
| IDX:CRAB | PT Toba Surimi Industries Tbk | 1031 | 1 | 0.0 | 0.00 | -1.048 |  | -1.05 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CRAB__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NELY__1d` |
| IDX:DGNS | PT Diagnos Laboratorium Utama Tbk | 1413 | 1 | 100.0 |  | 0.478 |  | 0.48 | -1.0 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DGNS__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2182 | 2 | 50.0 | 0.18 | -0.417 |  | -0.83 | -1.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SULI__1d` |
| IDX:ELIT | PT Data Sinergitama Jaya Tbk | 925 | 2 | 50.0 | 0.46 | -0.278 | -0.305 | -0.56 | -3.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ELIT__1d` |
| IDX:SURI | PT Maja Agung Latexindo Tbk | 705 | 0 |  |  |  | -0.822 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SURI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SSTM__1d` |
| IDX:CASH | PT Cashlez Worldwide Indonesia Tbk | 1580 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CASH__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 2183 | 0 |  |  |  | -0.263 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2182 | 1 | 0.0 | 0.00 | -1.040 |  | -1.04 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GPRA__1d` |
| IDX:SCNP | PT Selaras Citra Nusantara Perkasa Tbk | 1499 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SCNP__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TARA__1d` |
| IDX:EAST | PT Eastparc Hotel Tbk | 1787 | 0 |  |  |  | -1.114 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-EAST__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DART__1d` |
| IDX:MUTU | PT Mutuagung Lestari Tbk | 789 | 2 | 0.0 | 0.00 | -1.250 |  | -2.48 | -2.5 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MUTU__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 2183 | 1 | 0.0 | 0.00 | -1.036 |  | -1.04 | -1.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AISA__1d` |
| IDX:FUJI | PT Fuji Finance Indonesia Tbk | 1787 | 2 | 50.0 | 1.38 | 0.201 |  | 0.39 | -3.3 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FUJI__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NIKL__1d` |
| IDX:FITT | PT Fortune Resources Investment Tbk | 1806 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FITT__1d` |
| IDX:KOCI | PT Kokoh Exa Nusantara Tbk | 749 | 1 | 0.0 | 0.00 | -0.888 |  | -0.89 | -0.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KOCI__1d` |
| IDX:BBSS | PT Bumi Benowo Sukses Sejahtera Tbk | 1592 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBSS__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RIGS__1d` |
| IDX:TYRE | PT King Tire Indonesia Tbk | 849 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TYRE__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AKPI__1d` |
| IDX:ZATA | PT Bersama Zatta Jaya Tbk | 966 | 2 | 0.0 | 0.00 | -0.170 |  | -0.34 | -2.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ZATA__1d` |
| IDX:HRME | PT Menteng Heritage Realty Tbk | 1848 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HRME__1d` |
| IDX:BOAT | PT Newport Marine Services TBK | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BOAT__1d` |
| IDX:MHKI | PT Multi Hanna Kreasindo Tbk | 627 | 0 |  |  |  | 0.606 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MHKI__1d` |
| IDX:HBAT | PT Minahasa Membangun Hebat Tbk | 791 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HBAT__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DPUM__1d` |
| IDX:TGUK | PT Platinum Wahab Nusantara Tbk | 810 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TGUK__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-APLI__1d` |
| IDX:UDNG | PT Agro Bahari Nusantara Tbk | 732 | 1 | 0.0 | 0.00 | -0.489 |  | -0.45 | -0.5 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-UDNG__1d` |
| IDX:BSML | PT Bintang Samudera Mandiri Lines Tbk | 1186 | 2 | 50.0 | 0.31 | -0.264 |  | -0.53 | -2.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BSML__1d` |
| IDX:CCSI | PT Communication Cable Systems Indonesia Tbk | 1802 | 0 |  |  |  | 2.252 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CCSI__1d` |
| IDX:ENAK | PT Champ Resto Indonesia Tbk | 1150 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ENAK__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 2183 | 4 | 50.0 | 0.33 | -0.184 |  | -0.74 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AHAP__1d` |
| IDX:HOPE | PT Harapan Duta Pertiwi Tbk | 1328 | 2 | 0.0 | 0.00 | -0.904 |  | -1.79 | -2.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HOPE__1d` |
| IDX:UVCR | PT Trimegah Karya Pratama Tbk | 1285 | 2 | 0.0 | 0.00 | -0.167 |  | -0.33 | -0.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-UVCR__1d` |
| IDX:KOKA | PT Koka Indonesia Tbk | 746 | 2 | 0.0 | 0.00 | -0.650 | 5.873 | -1.29 | -1.3 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KOKA__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 2183 | 2 | 0.0 | 0.00 | -0.321 |  | -0.64 | -0.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 2182 | 1 | 0.0 | 0.00 | -0.463 |  | -0.46 | -0.5 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KOBX__1d` |
| IDX:UFOE | PT Damai Sejahtera Abadi Tbk | 1402 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-UFOE__1d` |
| IDX:ESTA | PT Esta Multi Usaha Tbk | 1617 | 1 | 100.0 |  | 1.781 |  | 1.77 | -1.4 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ESTA__1d` |
| IDX:TRUE | PT Triniti Dinamik Tbk | 1317 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TRUE__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GOLD__1d` |
| IDX:NASA | PT Andalan Perkasa Abadi Tbk | 2183 | 0 |  |  |  | -1.228 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NASA__1d` |
| IDX:HALO | PT Haloni Jane Tbk | 903 | 0 |  |  |  | 3.545 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HALO__1d` |
| IDX:POLA | PT Pool Advista Finance Tbk | 1953 | 1 | 0.0 | 0.00 | -1.034 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-POLA__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BMSR__1d` |
| IDX:CRSN | PT Carsurin Tbk | 810 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CRSN__1d` |
| IDX:HOKI | PT Buyung Poetra Sembada Tbk | 2183 | 0 |  |  |  | 0.180 | 0.00 | 0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HOKI__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 2182 | 1 | 0.0 | 0.00 | -0.096 |  | -0.10 | -0.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DYAN__1d` |
| IDX:VAST | PT Vastland Indonesia Tbk | 903 | 1 | 0.0 | 0.00 | -1.024 | -0.320 | -1.02 | -1.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-VAST__1d` |
| IDX:SMLE | PT Sinergi Multi Lestarindo Tbk | 684 | 5 | 20.0 | 3.07 | 0.260 | 2.418 | 1.28 | -2.0 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMLE__1d` |
| IDX:INOV | PT Inocycle Technology Group Tbk | 1786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INOV__1d` |
| IDX:WINE | PT HATTEN BALI Tbk | 923 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WINE__1d` |
| IDX:PADA | PT Personel Alih Daya Tbk | 946 | 1 | 0.0 | 0.00 | -0.108 |  | -0.11 | -1.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PADA__1d` |
| IDX:WEGE | PT Wijaya Karya Bangunan Gedung Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WEGE__1d` |
| IDX:PIPA | PT Oxala Energy International Tbk | 863 | 4 | 0.0 | 0.00 | -0.672 | 21.458 | -2.66 | -2.7 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PIPA__1d` |
| IDX:BATR | PT Benteng Api Technic Tbk | 593 | 0 |  |  |  | -0.189 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BATR__1d` |
| IDX:RMKO | PT Royaltama Mulia Kontraktorindo Tbk | 796 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RMKO__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MICE__1d` |
| IDX:KLAS | PT Pelayaran Kurnia Lautan Semesta Tbk | 827 | 0 |  |  |  | 0.010 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KLAS__1d` |
| IDX:TOSK | PT Topindo Solusi Komunika Tbk | 664 | 1 | 0.0 | 0.00 | -1.035 | -1.075 | -1.03 | -1.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TOSK__1d` |
| IDX:SOFA | PT Solusi Environment Asia Tbk | 1539 | 2 | 0.0 | 0.00 | -0.589 |  | -1.17 | -1.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SOFA__1d` |
| IDX:ANDI | PT Andira Agro, Tbk | 2018 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ANDI__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TRUS__1d` |
| IDX:SATU | PT Kota Satu Properti Tbk | 1963 | 2 | 100.0 |  | 0.801 |  | 1.61 | -2.3 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SATU__1d` |
| IDX:KDTN | PT Puri Sentul Permai Tbk | 967 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KDTN__1d` |
| IDX:PTPS | PT Pulau Subur Tbk | 748 | 1 | 0.0 | 0.00 | -1.045 | 0.585 | -1.04 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PTPS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASRM__1d` |
| IDX:MPIX | PT Mitra Pedagang Indonesia Tbk | 664 | 1 | 100.0 |  | 2.469 | 0.056 | 2.47 | -2.7 | 5/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MPIX__1d` |
| IDX:NAYZ | PT Hassana Boga Sejahtera Tbk | 905 | 1 | 100.0 |  | 0.512 |  | 0.51 | -0.0 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NAYZ__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 2182 | 1 | 100.0 |  | 0.425 |  | 0.42 | -2.7 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TMPO__1d` |
| IDX:CSIS | PT Cahayasakti Investindo Sukses Tbk | 2182 | 1 | 100.0 |  | 5.843 | 1.329 | 5.83 | -1.7 | 5/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CSIS__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SDPC__1d` |
| IDX:NZIA | PT Nusantara Almazia Tbk | 1731 | 4 | 25.0 | 0.10 | -0.537 |  | -2.13 | -2.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NZIA__1d` |
| IDX:MEJA | PT Harta Djaya Karya Tbk | 663 | 1 | 0.0 | 0.00 | -0.314 |  | -0.31 | -2.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MEJA__1d` |
| IDX:HOMI | PT Grand House Mulia Tbk | 1496 | 1 | 100.0 |  | 0.008 |  | 0.01 | -0.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HOMI__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 2182 | 0 |  |  |  | -0.705 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 2183 | 2 | 50.0 | 1.15 | 0.084 |  | 0.16 | -3.7 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2183 | 1 | 0.0 | 0.00 | -0.026 |  | -0.03 | -0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KREN__1d` |
| IDX:DOSS | PT Global Sukses Digital Tbk | 553 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DOSS__1d` |
| IDX:JATI | PT Informasi Teknologi Indonesia Tbk | 849 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JATI__1d` |
| IDX:CSMI | PT Cipta Selera Murni Tbk | 1595 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CSMI__1d` |
| IDX:TRON | PT Teknologi Karya Digital Nusa Tbk | 883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TRON__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AMIN__1d` |
| IDX:YOII | PT Asuransi Digital Bersama TBK | 449 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-YOII__1d` |
| IDX:BINO | PT Perma Plasindo Tbk | 1201 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BINO__1d` |
| IDX:PEHA | PT Phapros Tbk | 1925 | 0 |  |  |  | -0.360 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PEHA__1d` |
| IDX:PART | PT Cipta Perdana Lancar Tbk | 576 | 0 |  |  |  | -1.024 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PART__1d` |
| IDX:SOLA | PT Xolare RCR Energy TBK | 612 | 0 |  |  |  | -0.839 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SOLA__1d` |
| IDX:DKHH | PT Cipta Sarana Medika Tbk | 375 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DKHH__1d` |
| IDX:PJHB | PT Pelayaran Jaya Hidup Baru TBK | 254 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PJHB__1d` |
| IDX:NAIK | PT Adiwarna Anugerah Abadi Tbk | 484 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NAIK__1d` |
| IDX:HAJJ | PT Arsy Buana Travelindo Tbk | 865 | 3 | 66.7 | 0.06 | -0.123 |  | -0.37 | -0.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HAJJ__1d` |
| IDX:TFAS | PT Telefast Indonesia Tbk | 1737 | 1 | 100.0 |  | 3.831 |  | 3.82 | -2.4 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TFAS__1d` |
| IDX:VTNY | PT Venteny Fortuna International Tbk | 941 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-VTNY__1d` |
| IDX:RELF | PT Graha Mitra Asia Tbk | 819 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RELF__1d` |
| IDX:IOTF | PT Sumber Sinergi Makmur Tbk | 749 | 0 |  |  |  | -0.475 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IOTF__1d` |
| IDX:CGAS | PT Citra Nusantara Gemilang Tbk | 686 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CGAS__1d` |
| IDX:BPTR | PT Batavia Prosperindo Trans Tbk | 2048 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BPTR__1d` |
| IDX:KBAG | PT Karya Bersama Anugerah Tbk | 1596 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KBAG__1d` |
| IDX:IKPM | PT Ikapharmindo Putramas Tbk | 726 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IKPM__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASJT__1d` |
| IDX:REAL | PT Repower Asia Indonesia Tbk | 1679 | 2 | 50.0 | 1.05 | 0.013 |  | 0.02 | -2.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-REAL__1d` |
| IDX:BAIK | PT Bersama Mencapai Puncak Tbk | 661 | 1 | 0.0 | 0.00 | -1.038 | -0.663 | -1.04 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BAIK__1d` |
| IDX:SAPX | PT Satria Antaran Prima Tbk | 1986 | 1 | 100.0 |  | 6.260 |  | 6.19 | -3.9 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SAPX__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 2183 | 3 | 0.0 | 0.00 | -0.606 |  | -1.80 | -2.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-APII__1d` |
| IDX:BOBA | PT Formosa Ingredient Factory Tbk | 1219 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BOBA__1d` |
| IDX:BEER | PT Jobubu Jarum Minahasa Tbk | 925 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BEER__1d` |
| IDX:MANG | PT Manggung Polahraya Tbk | 683 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MANG__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AIMS__1d` |
| IDX:WGSH | PT Wira Global Solusi Tbk | 1194 | 2 | 0.0 | 0.00 | -0.413 |  | -0.83 | -1.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WGSH__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASDM__1d` |
| IDX:CAKK | PT Cahayaputra Asa Keramik Tbk | 1965 | 0 |  |  |  | -0.389 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CAKK__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-EMDE__1d` |
| IDX:PURA | PT Putra Rajawali Kencana Tbk | 1645 | 2 | 0.0 | 0.00 | -0.242 |  | -0.48 | -1.5 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PURA__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CINT__1d` |
| IDX:ASHA | PT Cilacap Samudera Fishing Industry Tbk | 1083 | 2 | 0.0 | 0.00 | -0.708 |  | -1.41 | -1.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASHA__1d` |
| IDX:MAXI | PT Maxindo Karya Anugerah Tbk | 827 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MAXI__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RDTX__1d` |
| IDX:TAMA | PT Lancartama Sejati Tbk | 1637 | 1 | 0.0 | 0.00 | -0.735 |  | -0.73 | -1.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TAMA__1d` |
| IDX:NTBK | PT Nusatama Berkah Tbk | 1149 | 3 | 0.0 | 0.00 | -0.434 |  | -1.30 | -1.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NTBK__1d` |
| IDX:MCAS | PT M Cash Integrasi Tbk | 2182 | 0 |  |  |  | -0.766 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MCAS__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-VINS__1d` |
| IDX:OBAT | PT Brigit Biofarmaka Technologi Tbk | 446 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-OBAT__1d` |
| IDX:HELI | PT Jaya Trishindo Tbk | 2120 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HELI__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 2183 | 2 | 0.0 | 0.00 | -0.641 |  | -1.28 | -1.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ERTX__1d` |
| IDX:ACRO | PT Samcro Hyosung Adilestari Tbk | 683 | 0 |  |  |  | -0.431 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ACRO__1d` |
| IDX:LAPD | PT Leyand International Tbk | 2182 | 1 | 0.0 | 0.00 | -0.223 |  | -0.22 | -0.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MRAT__1d` |
| IDX:ZYRX | PT Zyrexindo Mandiri Buana Tbk | 1363 | 1 | 0.0 | 0.00 | -1.057 |  | -1.06 | -1.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ZYRX__1d` |
| IDX:ITIC | PT Indonesian Tobacco Tbk | 1790 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ITIC__1d` |
| IDX:SAGE | PT Saptausaha Gemilangindah Tbk | 883 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SAGE__1d` |
| IDX:NPGF | PT Nusa Palapa Gemilang Tbk | 1353 | 2 | 50.0 | 0.42 | -0.298 |  | -0.60 | -2.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NPGF__1d` |
| IDX:AYLS | PT Arkayana Lestari Grup Tbk | 1635 | 4 | 50.0 | 2.44 | 0.793 |  | 3.10 | -5.1 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AYLS__1d` |
| IDX:KBLV | PT First Media Tbk | 2182 | 1 | 0.0 | 0.00 | -0.665 |  | -0.66 | -0.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KBLV__1d` |
| IDX:TRJA | PT Transkon Jaya Tbk | 1506 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TRJA__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2183 | 2 | 50.0 | 2.88 | 1.004 |  | 1.97 | -3.3 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LPPS__1d` |
| IDX:EPAC | PT Megalestari Epack Sentosaraya Tbk | 1543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-EPAC__1d` |
| IDX:SLIS | PT Gaya Abadi Sempurna Tbk | 1723 | 7 | 14.3 | 0.01 | -0.606 |  | -4.16 | -4.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SLIS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ASBI__1d` |
| IDX:FWCT | PT Wijaya Cahaya Timber Tbk | 908 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FWCT__1d` |
| IDX:GRPM | PT Graha Prima Mentari Tbk | 810 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GRPM__1d` |
| IDX:DADA | PT Diamond Citra Propertindo Tbk | 1633 | 1 | 0.0 | 0.00 | -1.061 |  | -1.06 | -1.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DADA__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 2183 | 4 | 0.0 | 0.00 | -0.680 |  | -2.69 | -2.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RUIS__1d` |
| IDX:DIVA | PT Distribusi Voucher Nusantara Tbk | 1947 | 2 | 0.0 | 0.00 | -0.563 |  | -1.12 | -1.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DIVA__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2182 | 4 | 25.0 | 0.08 | -0.422 | -0.916 | -1.68 | -3.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DSFI__1d` |
| IDX:GPSO | PT Geoprima Solusi Tbk | 1258 | 0 |  |  |  | -0.475 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GPSO__1d` |
| IDX:INTD | PT Inter Delta Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2183 | 0 |  |  |  | -1.022 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WEHA__1d` |
| IDX:ATLA | PT Atlantis Subsea Indonesia Tbk | 627 | 0 |  |  |  | -0.770 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ATLA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2183 | 1 | 0.0 | 0.00 | -0.446 |  | -0.44 | -0.5 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LMPI__1d` |
| IDX:NINE | PT Techno9 Indonesia Tbk | 949 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NINE__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PUDP__1d` |
| IDX:LUCY | PT Lima Dua Lima Tiga Tbk | 1338 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LUCY__1d` |
| IDX:FIRE | PT Alfa Energi Investama Tbk | 2182 | 3 | 0.0 | 0.00 | -0.191 |  | -0.57 | -0.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FIRE__1d` |
| IDX:KLIN | PT Klinko Karya Imaji Tbk | 1032 | 0 |  |  |  | -1.062 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KLIN__1d` |
| IDX:PAMG | PT Bima Sakti Pertiwi Tbk | 1789 | 3 | 0.0 | 0.00 | -0.736 | -0.927 | -2.19 | -2.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PAMG__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TIRA__1d` |
| IDX:KAQI | PT Jantra Grupo Indonesia Tbk | 409 | 1 | 0.0 | 0.00 | -0.350 |  | -0.35 | -0.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KAQI__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 2183 | 4 | 25.0 | 0.04 | -0.199 |  | -0.79 | -0.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SDMU__1d` |
| IDX:PTMP | PT Mitra Pack Tbk | 885 | 0 |  |  |  | -1.016 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PTMP__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 2182 | 1 | 0.0 | 0.00 | -0.072 |  | -0.07 | -0.1 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KOPI__1d` |
| IDX:BAUT | PT Mitra Angkasa Sejahtera Tbk | 1156 | 1 | 0.0 | 0.00 | -1.342 |  | -1.34 | -1.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BAUT__1d` |
| IDX:OBMD | PT OBM Drilchem Tbk | 1192 | 1 | 0.0 | 0.00 | -1.024 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-OBMD__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PTIS__1d` |
| IDX:NASI | PT Wahana Inti Makmur Tbk | 1189 | 2 | 100.0 |  | 0.837 |  | 1.68 | -3.3 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NASI__1d` |
| IDX:LAND | PT Trimitra Propertindo Tbk | 2014 | 1 | 0.0 | 0.00 | -1.188 |  | -1.19 | -1.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LAND__1d` |
| IDX:YELO | PT Yelooo Integra Datanet Tbk | 1968 | 3 | 0.0 | 0.00 | -0.233 | -0.314 | -0.70 | -0.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-YELO__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 2182 | 2 | 50.0 | 3.31 | 0.775 |  | 1.54 | -2.8 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MBTO__1d` |
| IDX:DFAM | PT Dafam Property Indonesia Tbk | 2099 | 3 | 0.0 | 0.00 | -0.737 |  | -2.19 | -2.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DFAM__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2182 | 1 | 0.0 | 0.00 | -1.021 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RBMS__1d` |
| IDX:WOWS | PT Ginting Jaya Energi Tbk | 1699 | 1 | 0.0 | 0.00 | -1.020 |  | -1.02 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WOWS__1d` |
| IDX:MSIE | PT Multisarana Intan Eduka Tbk | 788 | 1 | 0.0 | 0.00 | -0.179 |  | -0.18 | -2.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MSIE__1d` |
| IDX:FLMC | PT Falmaco Nonwoven Industri Tbk | 1297 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-FLMC__1d` |
| IDX:OILS | PT Indo Oil Perkasa Tbk | 1258 | 2 | 100.0 |  | 1.095 |  | 2.19 | -2.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-OILS__1d` |
| IDX:PURI | PT Puri Global Sukses Tbk | 1498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PURI__1d` |
| IDX:AMMS | PT Agung Menjangan Mas Tbk | 1035 | 2 | 50.0 | 3.21 | 0.750 |  | 1.48 | -2.6 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AMMS__1d` |
| IDX:NANO | PT Nanotech Indonesia Global Tbk | 1130 | 1 | 0.0 | 0.00 | -0.694 | -0.163 | -0.69 | -1.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-NANO__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 2182 | 1 | 100.0 |  | 1.404 |  | 1.40 | -2.5 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TAXI__1d` |
| IDX:LABA | PT Green Power Group Tbk | 1317 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LABA__1d` |
| IDX:ESIP | PT Sinergi Inti Plastindo Tbk | 1695 | 1 | 0.0 | 0.00 | -1.033 |  | -1.03 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ESIP__1d` |
| IDX:ENZO | PT Morenzo Abadi Perkasa Tbk | 1494 | 2 | 0.0 | 0.00 | -0.821 |  | -1.63 | -1.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ENZO__1d` |
| IDX:JAYA | PT Armada Berjaya Trans Tbk | 1885 | 2 | 0.0 | 0.00 | -0.863 | -0.049 | -1.72 | -1.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JAYA__1d` |
| IDX:SBMA | PT Surya Biru Murni Acetylene Tbk | 1256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SBMA__1d` |
| IDX:ISEA | PT Indo American Seafoods Tbk | 575 | 0 |  |  |  | -0.747 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ISEA__1d` |
| IDX:MEDS | PT Hetzer Medical Indonesia Tbk | 1031 | 3 | 0.0 | 0.00 | -0.472 |  | -1.41 | -2.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MEDS__1d` |
| IDX:BAPI | PT Bhakti Agung Propertindo Tbk | 1738 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BAPI__1d` |
| IDX:LAJU | PT Jasa Berdikari Logistics Tbk | 911 | 3 | 33.3 | 1.37 | 0.071 | 0.362 | 0.21 | -3.5 | 3/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LAJU__1d` |
| IDX:RGAS | PT Kian Santang Muliatama Tbk | 726 | 0 |  |  |  | -0.974 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RGAS__1d` |
| IDX:GRPH | PT Griptha Putra Persada Tbk | 678 | 1 | 100.0 |  | 2.630 | -0.303 | 2.63 | -2.0 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-GRPH__1d` |
| IDX:SMKM | PT Sumber Mas Konstruksi Tbk | 1131 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SMKM__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 2182 | 1 | 0.0 | 0.00 | -0.410 |  | -0.41 | -2.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ICON__1d` |
| IDX:OLIV | PT Atlas Nexus Group Tbk | 1090 | 1 | 0.0 | 0.00 | -0.628 |  | -0.63 | -0.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-OLIV__1d` |
| IDX:MERI | PT Merry Riana Edukasi Tbk | 337 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MERI__1d` |
| IDX:CTTH | PT Citatah Tbk | 2182 | 1 | 0.0 | 0.00 | -0.962 |  | -0.96 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CTTH__1d` |
| IDX:PPRI | PT Paperocks Indonesia Tbk | 790 | 0 |  |  |  | -0.464 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PPRI__1d` |
| IDX:SICO | PT Sigma Energy Compressindo Tbk | 1109 | 1 | 100.0 |  | 0.787 |  | 0.79 | -1.1 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SICO__1d` |
| IDX:TOOL | PT Rohartindo Nusantara Luas Tbk | 1032 | 3 | 0.0 | 0.00 | -0.786 |  | -2.34 | -2.3 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TOOL__1d` |
| IDX:WINR | PT Winner Nusantara Jaya Tbk | 1099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WINR__1d` |
| IDX:CHEM | PT Chemstar Indonesia Tbk | 1054 | 2 | 0.0 | 0.00 | -0.796 |  | -1.58 | -2.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CHEM__1d` |
| IDX:KKES | PT Kusuma Kemindo Sentosa Tbk | 1033 | 1 | 0.0 | 0.00 | -1.371 |  | -1.37 | -2.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KKES__1d` |
| IDX:JAST | PT. Jasnita Telekomindo Tbk | 1825 | 2 | 0.0 | 0.00 | -0.550 |  | -1.10 | -2.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-JAST__1d` |
| IDX:KUAS | PT Ace Oldfields Tbk | 1224 | 2 | 0.0 | 0.00 | -0.309 |  | -0.62 | -1.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KUAS__1d` |
| IDX:PCAR | PT Prima Cakrawala Abadi Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PCAR__1d` |
| IDX:SNLK | PT Sunter Lakeside Hotel Tbk | 1364 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SNLK__1d` |
| IDX:OPMS | PT Optima Prima Metal Sinergi Tbk | 1733 | 0 |  |  |  | -0.817 | 0.00 | 0.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-OPMS__1d` |
| IDX:ISAP | PT Isra Presisi Indonesia Tbk | 945 | 1 | 100.0 |  | 1.281 |  | 1.28 | -1.9 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-ISAP__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 2182 | 3 | 0.0 | 0.00 | -0.788 | 1.506 | -2.35 | -3.6 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-INAI__1d` |
| IDX:KIOS | PT Kioson Komersial Indonesia Tbk | 2183 | 1 | 0.0 | 0.00 | -0.427 |  | -0.43 | -0.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KIOS__1d` |
| IDX:KRYA | PT Bangun Karya Perkasa Jaya Tbk | 1042 | 1 | 0.0 | 0.00 | -1.017 |  | -1.01 | -1.0 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KRYA__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 2183 | 1 | 0.0 | 0.00 | -0.669 |  | -0.67 | -0.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MIRA__1d` |
| IDX:RUNS | PT Global Sukses Solusi Tbk | 1256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RUNS__1d` |
| IDX:MPOW | PT Megapower Makmur Tbk | 2182 | 4 | 25.0 | 0.01 | -0.651 |  | -2.58 | -2.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-MPOW__1d` |
| IDX:LUCK | PT Sentral Mitra Informatika Tbk | 1945 | 3 | 33.3 | 1.08 | 0.037 | 2.511 | 0.10 | -1.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LUCK__1d` |
| IDX:KJEN | PT Krida Jaringan Nusantara Tbk | 1793 | 4 | 50.0 | 2.05 | 0.311 |  | 1.22 | -1.8 | 4/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KJEN__1d` |
| IDX:TNCA | PT Trimuda Nuansa Citra Tbk | 2055 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-TNCA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 2182 | 1 | 0.0 | 0.00 | -1.015 |  | -1.01 | -1.2 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BAPA__1d` |
| IDX:IKAN | PT Era Mandiri Cemerlang Tbk | 1635 | 2 | 0.0 | 0.00 | -0.736 |  | -1.47 | -1.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-IKAN__1d` |
| IDX:RCCC | PT Utama Radar Cahaya Tbk | 1037 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RCCC__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 2183 | 2 | 0.0 | 0.00 | -0.822 |  | -1.63 | -1.7 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-DEFI__1d` |
| IDX:HDIT | PT Hensel Davest Indonesia Tbk | 1784 | 1 | 0.0 | 0.00 | -0.723 |  | -0.72 | -1.9 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HDIT__1d` |
| IDX:SPRE | PT Soraya Berjaya Indonesia Tbk | 578 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-SPRE__1d` |
| IDX:LMAX | PT Lupromax Pelumas Indonesia Tbk | 789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LMAX__1d` |
| IDX:BRRC | PT Raja Roti Cemerlang Tbk | 448 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BRRC__1d` |
| IDX:LOPI | PT Logisticsplus International Tbk | 746 | 1 | 0.0 | 0.00 | -0.947 | 0.667 | -0.95 | -1.0 | 2/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-LOPI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 2183 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-HADE__1d` |
| IDX:PLAN | PT Planet Properindo Jaya Tbk | 1493 | 1 | 0.0 | 0.00 | -0.357 |  | -0.36 | -1.4 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-PLAN__1d` |
| IDX:AEGS | PT. Anugerah Spareparts Sejahtera Tbk | 767 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-AEGS__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 2182 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-RICY__1d` |
| IDX:WIDI | PT Widiant Jaya Krenindo Tbk | 810 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-WIDI__1d` |
| IDX:BMBL | PT Lavender Bina Cendikia Tbk | 922 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-BMBL__1d` |
| IDX:CLEO | PT Sariguna Primatirta Tbk | 2183 | 2 | 50.0 | 0.06 | -0.170 | -0.520 | -0.34 | -1.8 | 1/6 | iterate | `batch.9b35c10713eb.idx-avwap-reclaim-momentum__IDX-CLEO__1d` |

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
