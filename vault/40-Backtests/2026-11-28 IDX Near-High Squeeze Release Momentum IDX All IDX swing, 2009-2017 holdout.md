---
type: backtest
strategy: "[[IDX Near-High Squeeze Release Momentum]]"
symbols: [IDX All IDX]
timeframe: 1d
period: 2009-01-01 → 2018-01-01 (end exclusive)
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-28
---
# 2026-11-28 IDX Near-High Squeeze Release Momentum IDX All IDX swing

**Pooled result: works on 15 of 39 stocks with trades (422 tested); pooled OOS expectancy +0.32R over 47 trades: positive but too few trades to judge (the gate needs 100)**

Spec `strategies/idx-near-high-squeeze-release-momentum.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading it exits on the first close in profit) · universe All IDX, 838 stocks · data from 2009-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 422 / 39 / 15 |
| Positive share of stocks with trades | 38.5% |
| Median OOS expectancy (R) | -0.403 |
| Pooled OOS trades | 47 |
| Pooled OOS expectancy (R) | 0.318 |
| Pooled OOS win rate | 31.9% |
| Pooled OOS profit factor (in R) | 1.67 |
| Average trade, % of the position (net) | 2.91 |
| Average winner, % of the position (net) | 24.49 |
| Trades reaching the 10% minimum | 17.0% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 66 / 28 / 0.004 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 4 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 47 | ❌ |
| min_profit_factor | 1.30 | 1.67 | ✅ |
| max_drawdown_pct | 25 | 9.60 | ✅ |
| min_expectancy_r | 0.15 | 0.32 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.47 | ❌ |
| must_survive_2x_costs | True | 0.52 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **103,395,079** (3.40%), max drawdown -10.0%, 40 trades taken, 7 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:ANTM | 3 | 0.0 | 0.00 | -0.483 |
| IDX:HMSP | 3 | 0.0 | 0.00 | -0.718 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:BBCA | PT Bank Central Asia Tbk | 2177 | 1 | 100.0 |  | 0.266 | -0.008 | 0.26 | -0.8 | 3/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BBCA__1d` |
| IDX:BBRI | PT Bank Rakyat Indonesia (Persero) Tbk | 2177 | 0 |  |  |  | -0.493 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BBRI__1d` |
| IDX:BMRI | PT Bank Mandiri (Persero) Tbk | 2177 | 1 | 100.0 |  | 0.679 | 0.576 | 0.60 | -1.2 | 5/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BMRI__1d` |
| IDX:BYAN | PT Bayan Resources Tbk. | 1846 | 0 |  |  |  | 4.493 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BYAN__1d` |
| IDX:ASII | PT Astra International Tbk | 2177 | 0 |  |  |  | 1.051 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ASII__1d` |
| IDX:TLKM | Perusahaan Perseroan (Persero) PT Telekomunikasi Indonesia Tbk | 2178 | 1 | 100.0 |  | 0.423 | 0.292 | 0.42 | -1.8 | 5/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TLKM__1d` |
| IDX:DNET | PT Indoritel Makmur Internasional Tbk. | 1998 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DNET__1d` |
| IDX:SMMA | PT Sinar Mas Multiartha Tbk | 1699 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SMMA__1d` |
| IDX:BBNI | PT Bank Negara Indonesia (Persero) Tbk | 2177 | 1 | 0.0 | 0.00 | -0.590 | 1.695 | -0.58 | -1.5 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BBNI__1d` |
| IDX:SRAJ | PT Sejahteraraya Anugrahjaya Tbk | 1441 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SRAJ__1d` |
| IDX:TPIA | PT Chandra Asri Pacific Tbk | 1810 | 0 |  |  |  | -0.690 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TPIA__1d` |
| IDX:DSSA | PT Dian Swastatika Sentosa Tbk | 1199 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DSSA__1d` |
| IDX:CASA | PT Capital Financial Indonesia Tbk | 346 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CASA__1d` |
| IDX:ICBP | PT Indofood CBP Sukses Makmur Tbk | 2176 | 1 | 100.0 |  | 0.016 | 0.357 | 0.02 | -1.6 | 3/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ICBP__1d` |
| IDX:UNTR | PT United Tractors Tbk | 2176 | 1 | 100.0 |  | 2.081 | 0.041 | 2.01 | -1.3 | 5/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-UNTR__1d` |
| IDX:HMSP | PT Hanjaya Mandala Sampoerna Tbk | 2149 | 3 | 0.0 | 0.00 | -0.718 |  | -2.13 | -2.1 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-HMSP__1d` |
| IDX:BRPT | PT Barito Pacific Tbk | 2165 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BRPT__1d` |
| IDX:ADRO | PT Alamtri Resources Indonesia Tbk | 2176 | 0 |  |  |  | 1.125 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ADRO__1d` |
| IDX:ANTM | PT Antam (Persero) Tbk | 1579 | 3 | 0.0 | 0.00 | -0.483 |  | -1.44 | -2.2 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ANTM__1d` |
| IDX:INDF | PT Indofood Sukses Makmur Tbk | 2182 | 1 | 0.0 | 0.00 | -0.078 | -0.978 | -0.08 | -1.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INDF__1d` |
| IDX:UNVR | PT Unilever Indonesia Tbk | 2176 | 0 |  |  |  | 0.213 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-UNVR__1d` |
| IDX:BNLI | PT Bank Permata Tbk | 2141 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BNLI__1d` |
| IDX:BUMI | PT Bumi Resources Tbk | 2108 | 0 |  |  |  | -0.066 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BUMI__1d` |
| IDX:MEGA | PT Bank Mega Tbk | 1588 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MEGA__1d` |
| IDX:BDMN | PT Bank Danamon Indonesia Tbk | 2175 | 0 |  |  |  | 0.147 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BDMN__1d` |
| IDX:AMRT | PT Sumber Alfaria Trijaya Tbk | 2120 | 0 |  |  |  | 1.803 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AMRT__1d` |
| IDX:MDKA | PT Merdeka Copper Gold Tbk | 427 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MDKA__1d` |
| IDX:ISAT | PT Indosat Tbk | 2178 | 1 | 0.0 | 0.00 | -1.060 | -0.806 | -1.05 | -1.1 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ISAT__1d` |
| IDX:BRMS | PT Bumi Resources Minerals Tbk | 1704 | 0 |  |  |  | -0.300 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BRMS__1d` |
| IDX:IMPC | PT Impack Pratama Industri Tbk | 726 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-IMPC__1d` |
| IDX:GEMS | PT Golden Energy Mines Tbk | 861 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GEMS__1d` |
| IDX:BNGA | PT Bank CIMB Niaga Tbk | 2170 | 0 |  |  |  | -1.071 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BNGA__1d` |
| IDX:CPIN | PT Charoen Pokphand Indonesia Tbk | 2176 | 0 |  |  |  | 7.077 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CPIN__1d` |
| IDX:PGAS | PT Perusahaan Gas Negara (Persero) Tbk | 2177 | 0 |  |  |  | -1.064 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PGAS__1d` |
| IDX:INCO | PT Vale Indonesia Tbk | 2178 | 0 |  |  |  | -1.235 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INCO__1d` |
| IDX:INKP | PT Indah Kiat Pulp & Paper Tbk | 2176 | 1 | 0.0 | 0.00 | -1.067 | -1.045 | -1.06 | -1.2 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INKP__1d` |
| IDX:KLBF | PT Kalbe Farma Tbk. | 2177 | 0 |  |  |  | 2.643 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KLBF__1d` |
| IDX:PTBA | PT Bukit Asam (Persero) Tbk | 2176 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PTBA__1d` |
| IDX:MYOR | PT Mayora Indah Tbk | 2152 | 0 |  |  |  | 3.266 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MYOR__1d` |
| IDX:EXCL | PT XLSMART Telecom Sejahtera Tbk | 2166 | 0 |  |  |  | -1.140 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-EXCL__1d` |
| IDX:GGRM | PT Gudang Garam Tbk | 2177 | 0 |  |  |  | 1.980 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GGRM__1d` |
| IDX:MEDC | PT Medco Energi Internasional Tbk | 2177 | 0 |  |  |  | -0.940 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MEDC__1d` |
| IDX:TBIG | PT Tower Bersama Infrastructure Tbk | 1738 | 0 |  |  |  | 0.274 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TBIG__1d` |
| IDX:NISP | PT Bank OCBC NISP Tbk | 1587 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-NISP__1d` |
| IDX:ITMG | PT Indo Tambangraya Megah Tbk | 2153 | 0 |  |  |  | -1.551 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ITMG__1d` |
| IDX:AKRA | PT AKR Corporindo Tbk | 2176 | 0 |  |  |  | 7.528 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AKRA__1d` |
| IDX:BTPN | PT Bank SMBC Indonesia Tbk | 2115 | 0 |  |  |  | -1.102 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BTPN__1d` |
| IDX:PTRO | PT Petrosea Tbk | 2157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PTRO__1d` |
| IDX:TINS | PT TIMAH Tbk | 2176 | 1 | 100.0 |  | 1.568 | 0.062 | 1.57 | -2.2 | 5/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TINS__1d` |
| IDX:BINA | PT Bank Ina Perdana Tbk | 593 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BINA__1d` |
| IDX:SRTG | PT Saratoga Investama Sedaya Tbk | 823 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SRTG__1d` |
| IDX:TOWR | PT Sarana Menara Nusantara Tbk. | 1698 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TOWR__1d` |
| IDX:ENRG | PT Energi Mega Persada Tbk | 2101 | 0 |  |  |  | -0.678 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ENRG__1d` |
| IDX:ULTJ | PT Ultrajaya Milk Industry & Trading Company Tbk | 2110 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ULTJ__1d` |
| IDX:SILO | PT Siloam International Hospitals Tbk | 1033 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SILO__1d` |
| IDX:INTP | PT Indocement Tunggal Prakarsa Tbk | 2176 | 1 | 0.0 | 0.00 | -0.117 | 0.367 | -0.11 | -1.5 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INTP__1d` |
| IDX:MIKA | PT Mitra Keluarga Karyasehat Tbk | 662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MIKA__1d` |
| IDX:JSMR | PT Jasa Marga (Persero) Tbk | 2177 | 0 |  |  |  | 0.381 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-JSMR__1d` |
| IDX:AALI | PT Astra Agro Lestari Tbk | 2176 | 0 |  |  |  | 0.129 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AALI__1d` |
| IDX:PNBN | PT Bank Pan Indonesia Tbk | 2155 | 0 |  |  |  | 1.586 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PNBN__1d` |
| IDX:SMAR | PT Sinar Mas Agro Resources and Technology Tbk | 1831 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SMAR__1d` |
| IDX:MAPI | PT. Mitra Adiperkasa Tbk | 2173 | 1 | 100.0 |  | 0.187 |  | 0.19 | -1.3 | 4/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MAPI__1d` |
| IDX:TKIM | PT Pabrik Kertas Tjiwi Kimia Tbk | 2170 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TKIM__1d` |
| IDX:GIAA | PT. Garuda Indonesia (Persero) Tbk | 1662 | 0 |  |  |  | -1.042 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GIAA__1d` |
| IDX:MKPI | PT Metropolitan Kentjana Tbk | 1520 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MKPI__1d` |
| IDX:ADES | PT Akasha Wira International Tbk | 2149 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ADES__1d` |
| IDX:EMTK | PT Elang Mahkota Teknologi Tbk | 1471 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-EMTK__1d` |
| IDX:JPFA | PT Japfa Comfeed Indonesia Tbk | 2172 | 1 | 0.0 | 0.00 | -1.046 | -1.049 | -1.04 | -1.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-JPFA__1d` |
| IDX:BSWD | PT Bank of India Indonesia Tbk | 1261 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BSWD__1d` |
| IDX:BSIM | PT Bank Sinarmas Tbk | 1567 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BSIM__1d` |
| IDX:MLPT | PT Multipolar Technology Tbk | 840 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MLPT__1d` |
| IDX:POWR | PT Cikarang Listrindo Tbk | 372 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-POWR__1d` |
| IDX:JRPT | PT Jaya Real Property, Tbk. | 1929 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-JRPT__1d` |
| IDX:AUTO | PT Astra Otoparts Tbk | 2171 | 0 |  |  |  | 2.351 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AUTO__1d` |
| IDX:BBTN | PT Bank Tabungan Negara (Persero) Tbk | 1944 | 2 | 50.0 | 9.32 | 0.726 |  | 1.44 | -1.6 | 4/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BBTN__1d` |
| IDX:PWON | PT Pakuwon Jati Tbk | 2114 | 1 | 0.0 | 0.00 | -0.776 | 1.018 | -0.77 | -0.8 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PWON__1d` |
| IDX:MLBI | PT Multi Bintang Indonesia Tbk | 2008 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MLBI__1d` |
| IDX:DSNG | PT Dharma Satya Nusantara Tbk | 1053 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DSNG__1d` |
| IDX:BSSR | PT Baramulti Suksessarana Tbk | 687 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BSSR__1d` |
| IDX:BBHI | PT Allo Bank Indonesia Tbk | 455 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BBHI__1d` |
| IDX:BNII | PT Bank Maybank Indonesia Tbk | 2172 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BNII__1d` |
| IDX:BFIN | PT BFI Finance Indonesia Tbk | 1807 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BFIN__1d` |
| IDX:CITA | PT Cita Mineral Investindo Tbk | 929 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CITA__1d` |
| IDX:LSIP | PT Perusahaan Perkebunan London Sumatra Indonesia Tbk | 2176 | 0 |  |  |  | 0.578 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LSIP__1d` |
| IDX:SMGR | PT Semen Indonesia (Persero) Tbk | 2177 | 0 |  |  |  | -0.306 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SMGR__1d` |
| IDX:FORU | PT Fortune Indonesia Tbk | 1827 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-FORU__1d` |
| IDX:AGII | PT Samator Indo Gas Tbk | 302 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AGII__1d` |
| IDX:STTP | PT Siantar Top Tbk | 1435 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-STTP__1d` |
| IDX:PSAB | PT J Resources Asia Pasifik Tbk | 1680 | 0 |  |  |  | -0.305 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PSAB__1d` |
| IDX:SIDO | PT Industri Jamu dan Farmasi Sido Muncul Tbk | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SIDO__1d` |
| IDX:TSPC | PT Tempo Scan Pacific Tbk | 2174 | 0 |  |  |  | 1.392 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TSPC__1d` |
| IDX:DEWA | PT Darma Henwa Tbk | 1834 | 1 | 100.0 |  | 0.007 |  | 0.01 | -1.9 | 3/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DEWA__1d` |
| IDX:BSDE | PT Bumi Serpong Damai Tbk | 2173 | 1 | 0.0 | 0.00 | -1.051 | -0.117 | -1.03 | -1.1 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BSDE__1d` |
| IDX:ADMF | PT Adira Dinamika Multi Finance Tbk | 1789 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ADMF__1d` |
| IDX:RAJA | PT Rukun Raharja Tbk | 2099 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-RAJA__1d` |
| IDX:SMSM | PT Selamat Sempurna Tbk | 2117 | 0 |  |  |  | -0.425 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SMSM__1d` |
| IDX:CTRA | PT Ciputra Development Tbk | 2176 | 1 | 0.0 | 0.00 | -0.813 | 0.519 | -0.81 | -1.2 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CTRA__1d` |
| IDX:BUVA | PT Bukit Uluwatu Villa Tbk | 1543 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BUVA__1d` |
| IDX:SIMP | PT Salim Ivomas Pratama Tbk | 1584 | 1 | 100.0 |  | 4.656 |  | 4.65 | -2.0 | 4/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SIMP__1d` |
| IDX:SSMS | PT Sawit Sumbermas Sarana Tbk. | 972 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SSMS__1d` |
| IDX:ESSA | PT ESSA Industries Indonesia Tbk. | 1178 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ESSA__1d` |
| IDX:HRUM | PT Harum Energy Tbk | 1749 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-HRUM__1d` |
| IDX:SCMA | PT Surya Citra Media Tbk | 2113 | 0 |  |  |  | 4.876 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SCMA__1d` |
| IDX:MIDI | PT Midi Utama Indonesia Tbk | 1384 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MIDI__1d` |
| IDX:CMNP | PT Citra Marga Nusaphala Persada Tbk | 2144 | 0 |  |  |  | 0.361 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CMNP__1d` |
| IDX:SMMT | PT Golden Eagle Energy Tbk | 1919 | 0 |  |  |  | -0.114 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SMMT__1d` |
| IDX:INDY | PT. Indika Energy Tbk | 2168 | 1 | 0.0 | 0.00 | -0.786 | 0.613 | -0.78 | -1.2 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INDY__1d` |
| IDX:PKPK | PT Paragon Karya Perkasa Tbk | 2048 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PKPK__1d` |
| IDX:ERAA | PT Erajaya Swasembada Tbk | 1450 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ERAA__1d` |
| IDX:DUTI | PT Duta Pertiwi Tbk | 1162 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DUTI__1d` |
| IDX:BBMD | PT Bank Mestika Dharma Tbk | 454 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BBMD__1d` |
| IDX:DMAS | PT Puradelta Lestari Tbk | 618 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DMAS__1d` |
| IDX:BMAS | PT Bank Kasikorn Indonesia Tbk | 633 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BMAS__1d` |
| IDX:BJBR | PT Bank Pembangunan Daerah Jawa Barat dan Banten Tbk | 1809 | 1 | 0.0 | 0.00 | -0.945 |  | -0.94 | -1.1 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BJBR__1d` |
| IDX:BJTM | PT Bank Pembangunan Daerah Jawa Timur Tbk | 1315 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BJTM__1d` |
| IDX:ABMM | PT ABM Investama Tbk | 976 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ABMM__1d` |
| IDX:ARTO | PT Bank Jago Tbk | 341 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ARTO__1d` |
| IDX:INPP | PT Indonesian Paradise Property Tbk | 1620 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INPP__1d` |
| IDX:SGRO | PT Prime Agri Resources Tbk | 2177 | 0 |  |  |  | -0.521 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SGRO__1d` |
| IDX:BOGA | PT Apollo Global Interactive Tbk | 245 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BOGA__1d` |
| IDX:SHIP | PT Sillo Maritime Perdana Tbk | 369 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SHIP__1d` |
| IDX:BKSL | PT Sentul City Tbk | 280 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BKSL__1d` |
| IDX:EPMT | PT Enseval Putera Megatrading Tbk. | 1407 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-EPMT__1d` |
| IDX:TFCO | PT Tifico Fiber Indonesia Tbk | 1222 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TFCO__1d` |
| IDX:TMAS | PT Temas Tbk. | 1017 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TMAS__1d` |
| IDX:BBKP | PT Bank KB Indonesia Tbk | 2175 | 0 |  |  |  | -0.684 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BBKP__1d` |
| IDX:ACES | PT Aspirasi Hidup Indonesia Tbk | 2166 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ACES__1d` |
| IDX:YULE | PT Yulie Sekuritas Indonesia Tbk | 1426 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-YULE__1d` |
| IDX:BIPI | PT Astrindo Nusantara Infrastruktur Tbk | 1880 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BIPI__1d` |
| IDX:MTLA | PT Metropolitan Land Tbk | 1483 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MTLA__1d` |
| IDX:PNLF | PT Panin Financial Tbk | 2153 | 0 |  |  |  | 0.072 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PNLF__1d` |
| IDX:UNIC | PT Unggul Indah Cahaya Tbk | 1490 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-UNIC__1d` |
| IDX:MTDL | PT Metrodata Electronics Tbk | 2163 | 0 |  |  |  | -0.631 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MTDL__1d` |
| IDX:SMDR | PT Samudera Indonesia Tbk | 2086 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SMDR__1d` |
| IDX:MBSS | PT Mitrabahtera Segara Sejati Tbk | 1624 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MBSS__1d` |
| IDX:SSIA | PT Surya Semesta Internusa Tbk | 2132 | 0 |  |  |  | 1.839 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SSIA__1d` |
| IDX:APIC | PT Pacific Strategic Financial Tbk | 824 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-APIC__1d` |
| IDX:MPMX | PT Mitra Pinasthika Mustika Tbk | 1103 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MPMX__1d` |
| IDX:SMRA | PT Summarecon Agung Tbk | 2177 | 0 |  |  |  | -0.105 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SMRA__1d` |
| IDX:BALI | PT Bali Towerindo Sentra Tbk | 762 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BALI__1d` |
| IDX:ALDO | PT Alkindo Naratama Tbk | 1269 | 0 |  |  |  | -0.934 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ALDO__1d` |
| IDX:TRIM | PT Trimegah Sekuritas Indonesia Tbk | 1971 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TRIM__1d` |
| IDX:ELSA | PT Elnusa Tbk | 2175 | 0 |  |  |  | 3.709 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ELSA__1d` |
| IDX:TGKA | PT Tigaraksa Satria Tbk | 1292 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TGKA__1d` |
| IDX:ANJT | PT Austindo Nusantara Jaya Tbk | 513 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ANJT__1d` |
| IDX:TOTL | PT Total Bangun Persada Tbk | 2176 | 0 |  |  |  | 1.459 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TOTL__1d` |
| IDX:MAYA | PT Bank Mayapada Internasional Tbk | 1844 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MAYA__1d` |
| IDX:GJTL | PT. Gajah Tunggal Tbk | 2176 | 0 |  |  |  | 0.364 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GJTL__1d` |
| IDX:UNSP | PT Bakrie Sumatera Plantations Tbk | 2046 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-UNSP__1d` |
| IDX:DKFT | PT Central Omega Resources Tbk | 1048 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DKFT__1d` |
| IDX:CASS | PT Cahaya Aero Services Tbk | 1245 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CASS__1d` |
| IDX:BULL | PT Buana Lintas Lautan Tbk | 1215 | 2 | 0.0 | 0.00 | -0.583 |  | -1.16 | -1.3 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BULL__1d` |
| IDX:SAME | PT Sarana Meditama Metropolitan Tbk | 1187 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SAME__1d` |
| IDX:LPPF | PT MDS Retailing Tbk | 1943 | 0 |  |  |  | -0.253 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LPPF__1d` |
| IDX:BIRD | PT Blue Bird Tbk | 753 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BIRD__1d` |
| IDX:ARNA | PT Arwana Citramulia Tbk | 2084 | 0 |  |  |  | -0.254 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ARNA__1d` |
| IDX:ARGO | PT Argo Pantes Tbk | 931 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ARGO__1d` |
| IDX:PALM | PT Provident Investasi Bersama Tbk | 911 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PALM__1d` |
| IDX:ASGR | PT Astra Graphia Tbk | 2140 | 0 |  |  |  | 2.709 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ASGR__1d` |
| IDX:JTPE | PT Jasuindo Tiga Perkasa Tbk | 2042 | 0 |  |  |  | -0.397 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-JTPE__1d` |
| IDX:TBLA | PT Tunas Baru Lampung Tbk | 2174 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TBLA__1d` |
| IDX:LPLI | PT Star Pacific Tbk | 2119 | 0 |  |  |  | -0.595 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LPLI__1d` |
| IDX:KRAS | PT Krakatau Steel (Persero) Tbk | 1716 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KRAS__1d` |
| IDX:WIIM | PT Wismilak Inti Makmur Tbk | 1202 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-WIIM__1d` |
| IDX:KPIG | PT MNC Tourism Indonesia Tbk | 2091 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KPIG__1d` |
| IDX:ABDA | PT Asuransi Bina Dana Arta Tbk | 1467 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ABDA__1d` |
| IDX:LPKR | PT Lippo Karawaci Tbk | 2177 | 0 |  |  |  | -0.234 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LPKR__1d` |
| IDX:NOBU | PT Bank Nationalnobu Tbk | 1075 | 0 |  |  |  | -1.108 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-NOBU__1d` |
| IDX:PRDA | PT Prodia Widyahusada Tbk | 243 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PRDA__1d` |
| IDX:JSPT | PT Jakarta Setiabudi Internasional Tbk | 898 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-JSPT__1d` |
| IDX:TOBA | PT TBS Energi Utama Tbk | 1202 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TOBA__1d` |
| IDX:NIRO | PT City Retail Developments Tbk | 1274 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-NIRO__1d` |
| IDX:DAYA | PT Duta Intidaya Tbk | 268 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DAYA__1d` |
| IDX:ISSP | PT Steel Pipe Industry of Indonesia Tbk | 1167 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ISSP__1d` |
| IDX:AGRO | PT Bank Raya Indonesia Tbk | 1948 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AGRO__1d` |
| IDX:IMAS | PT Indomobil Sukses Internasional Tbk | 1985 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-IMAS__1d` |
| IDX:SOCI | PT Soechi Lines Tbk | 736 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SOCI__1d` |
| IDX:HEXA | PT Hexindo Adiperkasa Tbk | 2148 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-HEXA__1d` |
| IDX:ARII | PT Atlas Resources Tbk | 1121 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ARII__1d` |
| IDX:AGRS | PT Bank IBK Indonesia Tbk | 653 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AGRS__1d` |
| IDX:BWPT | PT Eagle High Plantations Tbk | 1969 | 1 | 0.0 | 0.00 | -0.040 |  | -0.04 | -1.2 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BWPT__1d` |
| IDX:TOTO | PT Surya Toto Indonesia Tbk | 1849 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TOTO__1d` |
| IDX:IATA | PT Karya Pacific Energy Tbk | 2059 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-IATA__1d` |
| IDX:MDIA | PT Intermedia Capital Tbk | 577 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MDIA__1d` |
| IDX:BNBA | PT Bank Bumi Arta Tbk | 1898 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BNBA__1d` |
| IDX:PSKT | PT Red Planet Indonesia Tbk | 598 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PSKT__1d` |
| IDX:ROTI | PT Nippon Indosari Corpindo Tbk | 1818 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ROTI__1d` |
| IDX:INPC | PT Bank Artha Graha Internasional Tbk | 2141 | 0 |  |  |  | -0.054 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INPC__1d` |
| IDX:PNIN | PT Paninvest Tbk | 2147 | 0 |  |  |  | -1.051 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PNIN__1d` |
| IDX:BBYB | PT Bank Neo Commerce Tbk | 704 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BBYB__1d` |
| IDX:CENT | PT Centratama Telekomunikasi Indonesia Tbk | 1733 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CENT__1d` |
| IDX:SDRA | PT Bank Woori Saudara Indonesia 1906 Tbk | 1656 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SDRA__1d` |
| IDX:MBAP | PT Mitrabara Adiperdana Tbk | 352 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MBAP__1d` |
| IDX:RALS | PT Ramayana Lestari Sentosa Tbk | 2176 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-RALS__1d` |
| IDX:WINS | PT Wintermar Offshore Marine Tbk | 1701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-WINS__1d` |
| IDX:KIJA | PT Kawasan Industri Jababeka Tbk | 2160 | 2 | 50.0 | 1.20 | 0.050 | 1.719 | 0.10 | -0.7 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KIJA__1d` |
| IDX:LINK | PT Link Net Tbk | 802 | 2 | 0.0 | 0.00 | -0.783 |  | -1.54 | -1.5 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LINK__1d` |
| IDX:FISH | PT FKS Multi Agro Tbk | 1470 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-FISH__1d` |
| IDX:BLTZ | PT Graha Layar Prima Tbk | 343 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BLTZ__1d` |
| IDX:MCOR | PT Bank China Construction Bank Indonesia Tbk | 1991 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MCOR__1d` |
| IDX:ALKA | PT Alakasa Industrindo Tbk | 1327 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ALKA__1d` |
| IDX:OMRE | PT Indonesia Prima Property Tbk | 1006 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-OMRE__1d` |
| IDX:MYOH | PT Samindo Resources Tbk | 2021 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MYOH__1d` |
| IDX:BCIC | PT Bank JTrust Indonesia Tbk | 798 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BCIC__1d` |
| IDX:LPCK | PT Lippo Cikarang Tbk | 2096 | 0 |  |  |  | 6.615 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LPCK__1d` |
| IDX:FPNI | PT Lotte Chemical Titan Tbk | 1852 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-FPNI__1d` |
| IDX:BUKK | PT Bukaka Teknik Utama Tbk. | 511 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BUKK__1d` |
| IDX:SCCO | PT Supreme Cable Manufacturing & Commerce Tbk | 1703 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SCCO__1d` |
| IDX:VICO | PT Victoria Investama Tbk | 821 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-VICO__1d` |
| IDX:BRAM | PT Indo Kordsa Tbk | 1245 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BRAM__1d` |
| IDX:CPRO | PT Central Proteina Prima Tbk | 2073 | 1 | 0.0 | 0.00 | -1.033 | -1.086 | -1.03 | -1.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CPRO__1d` |
| IDX:BGTG | PT Bank Ganesha Tbk | 393 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BGTG__1d` |
| IDX:APLN | PT Agung Podomoro Land Tbk | 1722 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-APLN__1d` |
| IDX:KAEF | PT Kimia Farma Tbk | 2177 | 1 | 100.0 |  | 7.689 | 0.909 | 7.65 | -4.1 | 5/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KAEF__1d` |
| IDX:SMDM | PT Suryamas Dutamakmur Tbk | 1952 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SMDM__1d` |
| IDX:AMAG | PT Asuransi Multi Artha Guna Tbk | 2033 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AMAG__1d` |
| IDX:KINO | PT Kino Indonesia Tbk | 485 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KINO__1d` |
| IDX:ASRI | PT Alam Sutera Realty Tbk | 2146 | 0 |  |  |  | 1.034 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ASRI__1d` |
| IDX:ASSA | PT Adi Sarana Armada Tbk | 1233 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ASSA__1d` |
| IDX:BOLT | PT Garuda Metalindo Tbk | 591 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BOLT__1d` |
| IDX:DVLA | PT Darya-Varia Laboratoria Tbk | 1822 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DVLA__1d` |
| IDX:BACA | PT Bank Capital Indonesia Tbk | 2019 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BACA__1d` |
| IDX:LPGI | PT Lippo General Insurance Tbk | 1654 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LPGI__1d` |
| IDX:JAWA | PT Jaya Agra Wattie Tbk | 1561 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-JAWA__1d` |
| IDX:DNAR | PT Bank Oke Indonesia Tbk | 626 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DNAR__1d` |
| IDX:MMLP | PT Mega Manunggal Property Tbk | 521 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MMLP__1d` |
| IDX:BISI | PT BISI International Tbk | 852 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BISI__1d` |
| IDX:CTBN | PT Citra Tubindo Tbk | 1107 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CTBN__1d` |
| IDX:INDR | PT. Indo-Rama Synthetics Tbk | 1724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INDR__1d` |
| IDX:MERK | PT Merck Tbk | 1676 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MERK__1d` |
| IDX:VOKS | PT Voksel Electric Tbk | 1662 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-VOKS__1d` |
| IDX:IMJS | PT Indomobil Multi Jasa Tbk | 679 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-IMJS__1d` |
| IDX:KKGI | PT Resource Alam Indonesia Tbk | 2050 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KKGI__1d` |
| IDX:BKSW | PT Bank QNB Indonesia Tbk | 1680 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BKSW__1d` |
| IDX:PYFA | PT Pyridam Farma Tbk | 2139 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PYFA__1d` |
| IDX:SONA | PT Sona Topas Tourism Industry Tbk | 1157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SONA__1d` |
| IDX:INDS | PT Indospring Tbk | 1441 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INDS__1d` |
| IDX:FMII | PT Fortune Mate Indonesia Tbk | 1812 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-FMII__1d` |
| IDX:CSAP | PT Catur Sentosa Adiprana Tbk | 2168 | 1 | 0.0 | 0.00 | -0.258 |  | -0.26 | -0.3 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CSAP__1d` |
| IDX:BHIT | PT MNC Asia Holding Tbk | 2175 | 0 |  |  |  | 1.677 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BHIT__1d` |
| IDX:AMFG | PT Asahimas Flat Glass Tbk | 1945 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AMFG__1d` |
| IDX:BEKS | PT. Bank Pembangunan Daerah Banten, Tbk | 2120 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BEKS__1d` |
| IDX:TRST | PT Trias Sentosa Tbk | 1872 | 0 |  |  |  | -1.041 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TRST__1d` |
| IDX:PNBS | PT Bank Panin Dubai Syariah Tbk | 951 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PNBS__1d` |
| IDX:DLTA | PT Delta Djakarta Tbk | 1723 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DLTA__1d` |
| IDX:FAST | PT Fast Food Indonesia Tbk | 1815 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-FAST__1d` |
| IDX:CFIN | PT. Clipan Finance Indonesia Tbk | 2094 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CFIN__1d` |
| IDX:BVIC | PT Bank Victoria International Tbk | 2096 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BVIC__1d` |
| IDX:ACST | PT Acset Indonusa Tbk | 1062 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ACST__1d` |
| IDX:KBLI | PT KMI Wire and Cable Tbk | 2131 | 1 | 100.0 |  | 9.655 |  | 9.65 | -3.6 | 4/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KBLI__1d` |
| IDX:CEKA | PT Wilmar Cahaya Indonesia Tbk. | 1982 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CEKA__1d` |
| IDX:STAR | PT Calculus Global Ventures Tbk | 1466 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-STAR__1d` |
| IDX:HERO | PT DFI Retail Nusantara Tbk | 1771 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-HERO__1d` |
| IDX:JKON | PT Jaya Konstruksi Manggala Pratama Tbk | 1663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-JKON__1d` |
| IDX:LTLS | PT Lautan Luas Tbk | 1840 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LTLS__1d` |
| IDX:MAIN | PT Malindo Feedmill Tbk | 749 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MAIN__1d` |
| IDX:SMBR | PT Semen Baturaja (Persero) Tbk | 1079 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SMBR__1d` |
| IDX:PTSN | PT Sat Nusapersada Tbk | 1908 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PTSN__1d` |
| IDX:SIPD | PT Sreeya Sewu Indonesia Tbk | 2035 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SIPD__1d` |
| IDX:GSMF | PT Equity Development Investment Tbk | 1851 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GSMF__1d` |
| IDX:ATIC | PT Anabatic Technologies Tbk | 491 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ATIC__1d` |
| IDX:MLIA | PT Mulia Industrindo Tbk | 1847 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MLIA__1d` |
| IDX:PANS | PT Panin Sekuritas Tbk | 2059 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PANS__1d` |
| IDX:DILD | PT Intiland Development Tbk | 2116 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DILD__1d` |
| IDX:BKDP | PT Bukit Darmo Property Tbk | 1919 | 0 |  |  |  | -0.798 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BKDP__1d` |
| IDX:SKLT | PT Sekar Laut Tbk | 1063 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SKLT__1d` |
| IDX:BMTR | PT Global Mediacom Tbk | 2175 | 0 |  |  |  | 2.560 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BMTR__1d` |
| IDX:OASA | PT Maharaksa Biru Energi Tbk | 325 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-OASA__1d` |
| IDX:ARTA | PT Arthavest Tbk | 1539 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ARTA__1d` |
| IDX:EKAD | PT Ekadharma International Tbk | 2096 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-EKAD__1d` |
| IDX:NRCA | PT Nusa Raya Cipta Tbk | 1084 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-NRCA__1d` |
| IDX:BABP | PT Bank MNC Internasional Tbk | 1992 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BABP__1d` |
| IDX:TPMA | PT Trans Power Marine Tbk | 786 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TPMA__1d` |
| IDX:GWSA | PT Greenwood Sejahtera Tbk | 1406 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GWSA__1d` |
| IDX:TIFA | PT KDB Tifa Finance Tbk | 1458 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TIFA__1d` |
| IDX:SQMI | PT Wilton Makmur Indonesia Tbk. | 1357 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SQMI__1d` |
| IDX:TCID | PT. Mandom Indonesia Tbk | 1663 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TCID__1d` |
| IDX:ITMA | PT Sumber Energi Andalan Tbk | 1287 | 1 | 0.0 | 0.00 | -1.164 |  | -0.69 | -0.7 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ITMA__1d` |
| IDX:MNCN | PT. Media Nusantara Citra Tbk | 2176 | 0 |  |  |  | 0.675 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MNCN__1d` |
| IDX:BEST | PT Bekasi Fajar Industrial Estate Tbk | 1380 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BEST__1d` |
| IDX:WOMF | PT Wahana Ottomitra Multiartha Tbk | 2047 | 1 | 0.0 | 0.00 | -1.035 |  | -1.03 | -1.6 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-WOMF__1d` |
| IDX:BBLD | PT Buana Finance Tbk | 1408 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BBLD__1d` |
| IDX:BUDI | PT Budi Starch & Sweetener Tbk | 2134 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BUDI__1d` |
| IDX:DOID | PT Buma Internasional Grup Tbk | 2108 | 1 | 100.0 |  | 4.761 |  | 4.75 | -2.8 | 4/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DOID__1d` |
| IDX:TALF | PT Tunas Alfin Tbk | 420 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TALF__1d` |
| IDX:PPRO | PT Pembangunan Perumahan Properti Tbk | 625 | 0 |  |  |  | -1.044 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PPRO__1d` |
| IDX:MLPL | PT Multipolar Tbk | 2124 | 0 |  |  |  | 4.506 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MLPL__1d` |
| IDX:DGIK | PT Nusa Konstruksi Enjiniring Tbk | 2154 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DGIK__1d` |
| IDX:RELI | PT Reliance Sekuritas Indonesia Tbk | 1324 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-RELI__1d` |
| IDX:MPPA | PT Matahari Putra Prima Tbk | 2173 | 0 |  |  |  | 0.972 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MPPA__1d` |
| IDX:ELTY | PT Bakrieland Development Tbk | 1898 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ELTY__1d` |
| IDX:MGNA | PT Magna Investama Mandiri Tbk | 515 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MGNA__1d` |
| IDX:BCAP | PT MNC Kapital Indonesia Tbk | 1648 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BCAP__1d` |
| IDX:SKBM | PT Sekar Bumi Tbk | 705 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SKBM__1d` |
| IDX:GDST | PT Gunawan Dianjaya Steel Tbk | 1923 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GDST__1d` |
| IDX:TBMS | PT Tembaga Mulia Semanan Tbk | 1369 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TBMS__1d` |
| IDX:SPMA | PT Suparma Tbk | 2092 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SPMA__1d` |
| IDX:RANC | PT Supra Boga Lestari Tbk | 1256 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-RANC__1d` |
| IDX:MITI | PT Mitra Investindo Tbk | 1789 | 0 |  |  |  | 1.827 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MITI__1d` |
| IDX:JIHD | PT Jakarta International Hotels & Development Tbk | 1903 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-JIHD__1d` |
| IDX:BLTA | PT Berlian Laju Tanker Tbk | 1081 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BLTA__1d` |
| IDX:GMTD | PT Gowa Makassar Tourism Development Tbk | 1420 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GMTD__1d` |
| IDX:ADMG | PT. Polychem Indonesia Tbk | 2175 | 0 |  |  |  | -0.626 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ADMG__1d` |
| IDX:KDSI | PT Kedawung Setia Industrial Tbk | 1900 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KDSI__1d` |
| IDX:JGLE | PT Graha Andrasentra Propertindo Tbk | 356 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-JGLE__1d` |
| IDX:BRNA | PT Berlina Tbk | 2014 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BRNA__1d` |
| IDX:GZCO | PT Gozco Plantations Tbk | 2177 | 0 |  |  |  | -0.173 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GZCO__1d` |
| IDX:IPOL | PT Indopoly Swakarsa Industry Tbk | 1804 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-IPOL__1d` |
| IDX:PJAA | PT Pembangunan Jaya Ancol Tbk | 1952 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PJAA__1d` |
| IDX:SHID | PT Hotel Sahid Jaya International Tbk | 1999 | 0 |  |  |  | 11.794 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SHID__1d` |
| IDX:BPFI | PT Woori Finance Indonesia Tbk | 1148 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BPFI__1d` |
| IDX:IKBI | PT Sumi Indo Kabel Tbk | 1482 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-IKBI__1d` |
| IDX:WTON | PT Wijaya Karya Beton Tbk | 895 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-WTON__1d` |
| IDX:SAFE | PT Steady Safe Tbk | 1305 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SAFE__1d` |
| IDX:HDFA | PT Radana Bhaskara Finance Tbk | 937 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-HDFA__1d` |
| IDX:APEX | PT Apexindo Pratama Duta Tbk | 878 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-APEX__1d` |
| IDX:PBRX | PT Pan Brothers Tbk | 2095 | 0 |  |  |  | -1.398 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PBRX__1d` |
| IDX:KONI | PT Perdana Bangun Pusaka Tbk | 1128 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KONI__1d` |
| IDX:PTSP | PT Pioneerindo Gourmet International Tbk | 1157 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PTSP__1d` |
| IDX:SRSN | PT Indo Acidatama Tbk | 1765 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SRSN__1d` |
| IDX:BTEK | PT Bumi Teknokultura Unggul Tbk | 2102 | 1 | 0.0 | 0.00 | -1.041 | -0.756 | -1.04 | -1.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BTEK__1d` |
| IDX:JECC | PT Jembo Cable Company Tbk | 1424 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-JECC__1d` |
| IDX:CLPI | PT Colorpak Indonesia Tbk | 2032 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CLPI__1d` |
| IDX:BAJA | PT Saranacentral Bajatama Tbk | 1433 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BAJA__1d` |
| IDX:GTBO | PT Garda Tujuh Buana Tbk | 1314 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GTBO__1d` |
| IDX:YPAS | PT Yanaprima Hastapersada Tbk | 1374 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-YPAS__1d` |
| IDX:RODA | PT Pikko Land Development Tbk | 1488 | 0 |  |  |  | -1.060 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-RODA__1d` |
| IDX:TRIS | PT Trisula International Tbk | 1322 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TRIS__1d` |
| IDX:BIPP | PT Bhuwanatala Indah Permai Tbk | 2035 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BIPP__1d` |
| IDX:VIVA | PT Visi Media Asia Tbk | 1474 | 0 |  |  |  | -1.057 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-VIVA__1d` |
| IDX:PEGE | PT Panca Global Kapital Tbk | 1328 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PEGE__1d` |
| IDX:GDYR | PT Goodyear Indonesia Tbk | 1522 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GDYR__1d` |
| IDX:IDPR | PT Indonesia Pondasi Raya Tbk | 377 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-IDPR__1d` |
| IDX:PADI | PT Minna Padi Investama Sekuritas Tbk | 1368 | 1 | 0.0 | 0.00 | -0.963 | -0.570 | -0.96 | -1.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PADI__1d` |
| IDX:AKKU | PT Anugerah Kagum Karya Utama Tbk | 1329 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AKKU__1d` |
| IDX:MDLN | PT Modernland Realty Tbk | 2176 | 0 |  |  |  | 1.200 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MDLN__1d` |
| IDX:BAYU | PT Bayu Buana Tbk | 1615 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BAYU__1d` |
| IDX:LEAD | PT Logindo Samudramakmur Tbk. | 968 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LEAD__1d` |
| IDX:PANR | PT Panorama Sentrawisata Tbk | 2142 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PANR__1d` |
| IDX:NELY | PT Pelayaran Nelly Dwi Putri Tbk | 701 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-NELY__1d` |
| IDX:SULI | PT SLJ Global Tbk | 2151 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SULI__1d` |
| IDX:SSTM | PT Sunson Textile Manufacturer Tbk | 1842 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SSTM__1d` |
| IDX:VRNA | PT Mizuho Leasing Indonesia Tbk | 1817 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-VRNA__1d` |
| IDX:KBLM | PT Kabelindo Murni Tbk | 1853 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KBLM__1d` |
| IDX:GPRA | PT Perdana Gapuraprima Tbk | 2092 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GPRA__1d` |
| IDX:TARA | PT Agung Semesta Sejahtera Tbk | 839 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TARA__1d` |
| IDX:DART | PT Duta Anggada Realty Tbk. | 1336 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DART__1d` |
| IDX:AISA | PT FKS Food Sejahtera Tbk | 2173 | 1 | 0.0 | 0.00 | -0.403 | -0.364 | -0.40 | -1.3 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AISA__1d` |
| IDX:NIKL | PT Pelat Timah Nusantara Tbk | 1917 | 1 | 100.0 |  | 3.071 |  | 3.07 | -2.5 | 4/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-NIKL__1d` |
| IDX:RIGS | PT Rig Tenders Indonesia Tbk | 1873 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-RIGS__1d` |
| IDX:AKPI | PT Argha Karya Prima Industry Tbk | 1277 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AKPI__1d` |
| IDX:DPUM | PT Dua Putra Utama Makmur Tbk | 487 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DPUM__1d` |
| IDX:APLI | PT Asiaplast Industries Tbk | 2005 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-APLI__1d` |
| IDX:AHAP | PT Asuransi Harta Aman Pratama Tbk | 1644 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AHAP__1d` |
| IDX:BBRM | PT Pelayaran Nasional Bina Buana Raya Tbk | 961 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BBRM__1d` |
| IDX:KOBX | PT Kobexindo Tractors Tbk | 1177 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KOBX__1d` |
| IDX:GOLD | PT Visi Telekomunikasi Infrastruktur Tbk | 1178 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GOLD__1d` |
| IDX:BMSR | PT Bintang Mitra Semestaraya Tbk | 1393 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BMSR__1d` |
| IDX:MSKY | PT MNC Sky Vision Tbk | 1301 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MSKY__1d` |
| IDX:DYAN | PT Dyandra Media International Tbk | 1147 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DYAN__1d` |
| IDX:MICE | PT Multi Indocitra Tbk | 2001 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MICE__1d` |
| IDX:TRUS | PT Trust Finance Indonesia Tbk | 1132 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TRUS__1d` |
| IDX:ASRM | PT Asuransi Ramayana Tbk | 1198 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ASRM__1d` |
| IDX:TMPO | PT Tempo Inti Media Tbk | 2082 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TMPO__1d` |
| IDX:SDPC | PT Millennium Pharmacon International Tbk | 1864 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SDPC__1d` |
| IDX:OKAS | PT Ancora Indonesia Resources Tbk | 1871 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-OKAS__1d` |
| IDX:PNSE | PT Pudjiadi and Sons Tbk | 1329 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PNSE__1d` |
| IDX:BTON | PT Betonjaya Manunggal Tbk | 1834 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BTON__1d` |
| IDX:IKAI | PT Intikeramik Alamasri Industri Tbk | 1622 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-IKAI__1d` |
| IDX:ESTI | PT Ever Shine Tex Tbk | 1200 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ESTI__1d` |
| IDX:KREN | PT Quantum Clovera Investama Tbk | 2130 | 0 |  |  |  | -1.061 | 0.00 | 0.0 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KREN__1d` |
| IDX:AMIN | PT Ateliers Mecaniques D'Indonesie Tbk | 450 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AMIN__1d` |
| IDX:ASJT | PT Asuransi Jasa Tania Tbk | 887 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ASJT__1d` |
| IDX:LPIN | PT Multi Prima Sejahtera Tbk | 1417 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LPIN__1d` |
| IDX:WAPO | PT Wahana Pronatural Tbk | 1938 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-WAPO__1d` |
| IDX:PDES | PT Destinasi Tirta Nusantara Tbk | 1347 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PDES__1d` |
| IDX:APII | PT Arita Prima Indonesia Tbk | 495 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-APII__1d` |
| IDX:ASMI | PT Asuransi Maximus Graha Persada Tbk | 952 | 1 | 0.0 | 0.00 | -1.086 |  | -1.08 | -1.1 | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ASMI__1d` |
| IDX:AIMS | PT Artha Mahiya Investama Tbk | 1555 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AIMS__1d` |
| IDX:AKSI | PT Mineral Sumberdaya Mandiri Tbk | 1025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-AKSI__1d` |
| IDX:ASDM | PT Asuransi Dayin Mitra Tbk | 1468 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ASDM__1d` |
| IDX:EMDE | PT Megapolitan Developments Tbk | 1639 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-EMDE__1d` |
| IDX:CINT | PT Chitose Internasional Tbk | 843 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CINT__1d` |
| IDX:RDTX | PT Roda Vivatex Tbk | 1180 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-RDTX__1d` |
| IDX:VINS | PT Victoria Insurance Tbk | 498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-VINS__1d` |
| IDX:INCI | PT Intanwijaya Internasional Tbk | 1959 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INCI__1d` |
| IDX:ERTX | PT Eratex Djaja Tbk | 1643 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ERTX__1d` |
| IDX:LAPD | PT Leyand International Tbk | 1754 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LAPD__1d` |
| IDX:ECII | PT Electronic City Indonesia Tbk | 979 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ECII__1d` |
| IDX:MRAT | PT Mustika Ratu Tbk | 1999 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MRAT__1d` |
| IDX:KBLV | PT First Media Tbk | 1844 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KBLV__1d` |
| IDX:LPPS | PT Lenox Pasifik Investama Tbk | 2072 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LPPS__1d` |
| IDX:ASBI | PT Asuransi Bintang Tbk | 1669 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ASBI__1d` |
| IDX:PSDN | PT Prasidha Aneka Niaga Tbk | 1479 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PSDN__1d` |
| IDX:RUIS | PT Radiant Utama Interinsco Tbk | 2025 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-RUIS__1d` |
| IDX:DSFI | PT Dharma Samudera Fishing Industries Tbk | 2031 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DSFI__1d` |
| IDX:INTD | PT Inter Delta Tbk | 1076 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INTD__1d` |
| IDX:WEHA | PT WEHA Transportasi Indonesia Tbk | 2126 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-WEHA__1d` |
| IDX:LION | PT Lion Metal Works Tbk | 1411 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LION__1d` |
| IDX:LMPI | PT Langgeng Makmur Industri Tbk | 2086 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LMPI__1d` |
| IDX:PUDP | PT Pudjiadi Prestige Tbk | 902 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PUDP__1d` |
| IDX:TIRA | PT Tira Austenite Tbk | 1054 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TIRA__1d` |
| IDX:SDMU | PT Sidomulyo Selaras Tbk | 1498 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-SDMU__1d` |
| IDX:KOPI | PT Mitra Energi Persada Tbk | 635 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KOPI__1d` |
| IDX:PTIS | PT Indo Straits Tbk | 698 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PTIS__1d` |
| IDX:MBTO | PT Martina Berto Tbk | 1601 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MBTO__1d` |
| IDX:RBMS | PT Ristia Bintang Mahkotasejati Tbk | 2039 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-RBMS__1d` |
| IDX:GEMA | PT Gema Grahasarana Tbk | 1898 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-GEMA__1d` |
| IDX:PGLI | PT Pembangunan Graha Lestari Indah Tbk | 1724 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PGLI__1d` |
| IDX:TAXI | PT Express Transindo Utama Tbk | 1219 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-TAXI__1d` |
| IDX:ICON | PT Island Concepts Indonesia Tbk | 1490 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-ICON__1d` |
| IDX:CTTH | PT Citatah Tbk | 1966 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-CTTH__1d` |
| IDX:BCIP | PT Bumi Citra Permai Tbk | 1899 | 0 |  |  |  | 1.145 | 0.00 | 0.0 | 2/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BCIP__1d` |
| IDX:LRNA | PT Eka Sari Lorena Transport Tbk | 735 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-LRNA__1d` |
| IDX:INAI | PT Indal Aluminium Industry Tbk | 1893 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-INAI__1d` |
| IDX:PICO | PT Pelangi Indah Canindo Tbk | 1596 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-PICO__1d` |
| IDX:MIRA | PT Mitra International Resources Tbk | 1784 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-MIRA__1d` |
| IDX:BAPA | PT Bekasi Asri Pemula Tbk | 1851 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-BAPA__1d` |
| IDX:KICI | PT Kedaung Indah Can Tbk | 1623 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-KICI__1d` |
| IDX:DEFI | PT Danasupra Erapacific Tbk | 1285 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-DEFI__1d` |
| IDX:HADE | PT Himalaya Energi Perkasa Tbk | 1668 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-HADE__1d` |
| IDX:RICY | PT Ricky Putra Globalindo Tbk | 1891 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.2280d9d34f11.idx-near-high-squeeze-release-momentum__IDX-RICY__1d` |

## Not tested

- IDX:DCII: no data from yfinance for DCII.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BREN: no data from yfinance for BREN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AMMN: no data from yfinance for AMMN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MPRO: no data from yfinance for MPRO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AADI: no data from yfinance for AADI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:EMAS: no data from yfinance for EMAS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PANI: no data from yfinance for PANI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BRIS: no data from yfinance for BRIS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MORA: no data from yfinance for MORA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CDIA: no data from yfinance for CDIA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PGUN: no data from yfinance for PGUN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ADMR: no data from yfinance for ADMR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NCKL: no data from yfinance for NCKL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CUAN: no data from yfinance for CUAN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MBMA: no data from yfinance for MBMA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PGEO: no data from yfinance for PGEO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TAPG: no data from yfinance for TAPG.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CMRY: no data from yfinance for CMRY.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GOTO: no data from yfinance for GOTO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BELI: no data from yfinance for BELI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:FAPA: no data from yfinance for FAPA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MTEL: no data from yfinance for MTEL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:JARR: no data from yfinance for JARR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ARCI: no data from yfinance for ARCI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:LIFE: no data from yfinance for LIFE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MDIY: no data from yfinance for MDIY.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AVIA: no data from yfinance for AVIA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:VKTR: no data from yfinance for VKTR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MAPA: no data from yfinance for MAPA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NSSS: no data from yfinance for NSSS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CBDK: no data from yfinance for CBDK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SOHO: no data from yfinance for SOHO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MCOL: no data from yfinance for MCOL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MGLV: no data from yfinance for MGLV.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CMNT: no data from yfinance for CMNT.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CARE: no data from yfinance for CARE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SINI: no data from yfinance for SINI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SUPA: no data from yfinance for SUPA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PACK: no data from yfinance for PACK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ALII: no data from yfinance for ALII.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BNBR: index -1 is out of bounds for axis 0 with size 0
- IDX:STAA: no data from yfinance for STAA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BBSI: no data from yfinance for BBSI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BUKA: no data from yfinance for BUKA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PRAY: no data from yfinance for PRAY.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:YUPI: no data from yfinance for YUPI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GOOD: no data from yfinance for GOOD.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SGER: no data from yfinance for SGER.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BTPS: no data from yfinance for BTPS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NATO: no data from yfinance for NATO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CLAY: no data from yfinance for CLAY.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RISE: no data from yfinance for RISE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HEAL: no data from yfinance for HEAL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RLCO: no data from yfinance for RLCO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TLDN: no data from yfinance for TLDN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TCPI: no data from yfinance for TCPI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RMKE: no data from yfinance for RMKE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:VICI: no data from yfinance for VICI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:POLU: no data from yfinance for POLU.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HRTA: only 124 1d bars since 2009-01-01 (need at least 200)
- IDX:MSIN: no data from yfinance for MSIN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RATU: no data from yfinance for RATU.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CNMA: no data from yfinance for CNMA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:COIN: no data from yfinance for COIN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GMFI: only 56 1d bars since 2009-01-01 (need at least 200)
- IDX:DMND: no data from yfinance for DMND.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:FORE: no data from yfinance for FORE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WIFI: no data from yfinance for WIFI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:OMED: no data from yfinance for OMED.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PBID: only 11 1d bars since 2009-01-01 (need at least 200)
- IDX:CYBR: no data from yfinance for CYBR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DRMA: no data from yfinance for DRMA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TUGU: no data from yfinance for TUGU.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:INET: no data from yfinance for INET.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SURE: no data from yfinance for SURE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BPII: only 120 1d bars since 2009-01-01 (need at least 200)
- IDX:GGRP: no data from yfinance for GGRP.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WBSA: no data from yfinance for WBSA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ELPI: no data from yfinance for ELPI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HATM: no data from yfinance for HATM.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ARKO: no data from yfinance for ARKO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MKAP: no data from yfinance for MKAP.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SMIL: no data from yfinance for SMIL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MSTI: no data from yfinance for MSTI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MASB: no data from yfinance for MASB.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MARK: only 116 1d bars since 2009-01-01 (need at least 200)
- IDX:PSGO: no data from yfinance for PSGO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BEEF: no data from yfinance for BEEF.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AMAR: no data from yfinance for AMAR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DAAZ: no data from yfinance for DAAZ.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CBUT: no data from yfinance for CBUT.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KEJU: no data from yfinance for KEJU.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:FILM: no data from yfinance for FILM.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:JECX: no data from yfinance for JECX.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KEEN: no data from yfinance for KEEN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ROCK: no data from yfinance for ROCK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MDLA: no data from yfinance for MDLA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SAMF: no data from yfinance for SAMF.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SFAN: no data from yfinance for SFAN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PNGO: no data from yfinance for PNGO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:UANG: no data from yfinance for UANG.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PORT: only 176 1d bars since 2009-01-01 (need at least 200)
- IDX:MAPB: only 123 1d bars since 2009-01-01 (need at least 200)
- IDX:MGRO: no data from yfinance for MGRO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GOLF: no data from yfinance for GOLF.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BANK: no data from yfinance for BANK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BESS: no data from yfinance for BESS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NICL: no data from yfinance for NICL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SKRN: no data from yfinance for SKRN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MAHA: no data from yfinance for MAHA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AYAM: no data from yfinance for AYAM.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:EURO: no data from yfinance for EURO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MSJA: no data from yfinance for MSJA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:IPCC: no data from yfinance for IPCC.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PBSA: only 109 1d bars since 2009-01-01 (need at least 200)
- IDX:IFII: no data from yfinance for IFII.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KMTR: only 127 1d bars since 2009-01-01 (need at least 200)
- IDX:DGWG: no data from yfinance for DGWG.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TEBE: no data from yfinance for TEBE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CBRE: no data from yfinance for CBRE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BMHS: no data from yfinance for BMHS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PSSI: only 17 1d bars since 2009-01-01 (need at least 200)
- IDX:DOOH: no data from yfinance for DOOH.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BLES: no data from yfinance for BLES.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:VISI: no data from yfinance for VISI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MTMH: no data from yfinance for MTMH.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SPTO: no data from yfinance for SPTO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PMJS: no data from yfinance for PMJS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NICK: no data from yfinance for NICK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:UCID: no data from yfinance for UCID.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MMIX: no data from yfinance for MMIX.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:IFSH: no data from yfinance for IFSH.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ERAL: no data from yfinance for ERAL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SUNI: no data from yfinance for SUNI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KETR: no data from yfinance for KETR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HUMI: no data from yfinance for HUMI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NICE: no data from yfinance for NICE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MINA: only 152 1d bars since 2009-01-01 (need at least 200)
- IDX:DWGL: only 11 1d bars since 2009-01-01 (need at least 200)
- IDX:AGAR: no data from yfinance for AGAR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MKTR: no data from yfinance for MKTR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CSRA: no data from yfinance for CSRA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DEPO: no data from yfinance for DEPO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RONY: no data from yfinance for RONY.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:IPCM: only 4 1d bars since 2009-01-01 (need at least 200)
- IDX:NEST: no data from yfinance for NEST.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:POLI: no data from yfinance for POLI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CARS: only 159 1d bars since 2009-01-01 (need at least 200)
- IDX:ASLI: no data from yfinance for ASLI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:IRSX: no data from yfinance for IRSX.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DATA: no data from yfinance for DATA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TRGU: no data from yfinance for TRGU.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NETV: no data from yfinance for NETV.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NFCX: no data from yfinance for NFCX.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GTSI: no data from yfinance for GTSI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RANS: no data from yfinance for RANS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BLOG: no data from yfinance for BLOG.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:COCO: no data from yfinance for COCO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PSAT: no data from yfinance for PSAT.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RSGK: no data from yfinance for RSGK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WOOD: only 124 1d bars since 2009-01-01 (need at least 200)
- IDX:MINE: no data from yfinance for MINE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PDPP: no data from yfinance for PDPP.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:STRK: no data from yfinance for STRK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BUAH: no data from yfinance for BUAH.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TRIN: no data from yfinance for TRIN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GRIA: no data from yfinance for GRIA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PTPW: no data from yfinance for PTPW.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:LFLO: no data from yfinance for LFLO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DMMX: no data from yfinance for DMMX.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BSBK: no data from yfinance for BSBK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RAAM: no data from yfinance for RAAM.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HGII: no data from yfinance for HGII.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GHON: no data from yfinance for GHON.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BACH: no data from yfinance for BACH.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AXIO: no data from yfinance for AXIO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TAMU: only 149 1d bars since 2009-01-01 (need at least 200)
- IDX:BLUE: no data from yfinance for BLUE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BOLA: no data from yfinance for BOLA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GULA: no data from yfinance for GULA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CAMP: only 7 1d bars since 2009-01-01 (need at least 200)
- IDX:PGJO: no data from yfinance for PGJO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:FUTR: no data from yfinance for FUTR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KSIX: no data from yfinance for KSIX.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MOLI: no data from yfinance for MOLI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AMOR: no data from yfinance for AMOR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:IPTV: no data from yfinance for IPTV.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AMAN: no data from yfinance for AMAN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:EMMI: no data from yfinance for EMMI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PPRE: only 23 1d bars since 2009-01-01 (need at least 200)
- IDX:MTWI: only 54 1d bars since 2009-01-01 (need at least 200)
- IDX:URBN: no data from yfinance for URBN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KOTA: no data from yfinance for KOTA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WMPP: no data from yfinance for WMPP.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SOTS: no data from yfinance for SOTS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CITY: no data from yfinance for CITY.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RSCH: no data from yfinance for RSCH.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MPXL: no data from yfinance for MPXL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SOSS: no data from yfinance for SOSS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:INDO: no data from yfinance for INDO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KING: no data from yfinance for KING.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ASLC: no data from yfinance for ASLC.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ASPR: no data from yfinance for ASPR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CBPE: no data from yfinance for CBPE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:IBOS: no data from yfinance for IBOS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ZONE: no data from yfinance for ZONE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PEVE: no data from yfinance for PEVE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:IRRA: no data from yfinance for IRRA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BELL: only 60 1d bars since 2009-01-01 (need at least 200)
- IDX:VERN: no data from yfinance for VERN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ATAP: no data from yfinance for ATAP.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GUNA: no data from yfinance for GUNA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SMGA: no data from yfinance for SMGA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WMUU: no data from yfinance for WMUU.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AREA: no data from yfinance for AREA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:LABS: no data from yfinance for LABS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BDKR: no data from yfinance for BDKR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DEWI: no data from yfinance for DEWI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ASPI: no data from yfinance for ASPI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AWAN: no data from yfinance for AWAN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SWID: no data from yfinance for SWID.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GTRA: no data from yfinance for GTRA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:UNIQ: no data from yfinance for UNIQ.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PZZA: no data from yfinance for PZZA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BABY: no data from yfinance for BABY.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PMUI: no data from yfinance for PMUI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WIRG: no data from yfinance for WIRG.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SMKL: no data from yfinance for SMKL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SEMA: no data from yfinance for SEMA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:LIVE: no data from yfinance for LIVE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MDKI: only 66 1d bars since 2009-01-01 (need at least 200)
- IDX:PRIM: no data from yfinance for PRIM.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GLVA: no data from yfinance for GLVA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:FOLK: no data from yfinance for FOLK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CHIP: no data from yfinance for CHIP.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CHEK: no data from yfinance for CHEK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:IDEA: no data from yfinance for IDEA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KMDS: no data from yfinance for KMDS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HAIS: no data from yfinance for HAIS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HYGN: no data from yfinance for HYGN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:UNTD: no data from yfinance for UNTD.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CRAB: no data from yfinance for CRAB.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DGNS: no data from yfinance for DGNS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ELIT: no data from yfinance for ELIT.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SURI: no data from yfinance for SURI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CASH: no data from yfinance for CASH.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SCNP: no data from yfinance for SCNP.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:EAST: no data from yfinance for EAST.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MUTU: no data from yfinance for MUTU.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:FUJI: no data from yfinance for FUJI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:FITT: no data from yfinance for FITT.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KOCI: no data from yfinance for KOCI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BBSS: no data from yfinance for BBSS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TYRE: no data from yfinance for TYRE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ZATA: no data from yfinance for ZATA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HRME: no data from yfinance for HRME.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BOAT: no data from yfinance for BOAT.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MHKI: no data from yfinance for MHKI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HBAT: no data from yfinance for HBAT.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TGUK: no data from yfinance for TGUK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:UDNG: no data from yfinance for UDNG.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BSML: no data from yfinance for BSML.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CCSI: no data from yfinance for CCSI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ENAK: no data from yfinance for ENAK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HOPE: no data from yfinance for HOPE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:UVCR: no data from yfinance for UVCR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KOKA: no data from yfinance for KOKA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:UFOE: no data from yfinance for UFOE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ESTA: no data from yfinance for ESTA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TRUE: no data from yfinance for TRUE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NASA: only 97 1d bars since 2009-01-01 (need at least 200)
- IDX:HALO: no data from yfinance for HALO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:POLA: no data from yfinance for POLA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CRSN: no data from yfinance for CRSN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HOKI: only 124 1d bars since 2009-01-01 (need at least 200)
- IDX:VAST: no data from yfinance for VAST.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SMLE: no data from yfinance for SMLE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:INOV: no data from yfinance for INOV.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WINE: no data from yfinance for WINE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PADA: no data from yfinance for PADA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WEGE: only 19 1d bars since 2009-01-01 (need at least 200)
- IDX:PIPA: no data from yfinance for PIPA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BATR: no data from yfinance for BATR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RMKO: no data from yfinance for RMKO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KLAS: no data from yfinance for KLAS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TOSK: no data from yfinance for TOSK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SOFA: no data from yfinance for SOFA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ANDI: no data from yfinance for ANDI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SATU: no data from yfinance for SATU.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:JELI: no data from yfinance for JELI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KDTN: no data from yfinance for KDTN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PTPS: no data from yfinance for PTPS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MPIX: no data from yfinance for MPIX.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NAYZ: no data from yfinance for NAYZ.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CSIS: only 114 1d bars since 2009-01-01 (need at least 200)
- IDX:NZIA: no data from yfinance for NZIA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MEJA: no data from yfinance for MEJA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HOMI: no data from yfinance for HOMI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DOSS: no data from yfinance for DOSS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:JATI: no data from yfinance for JATI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CSMI: no data from yfinance for CSMI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TRON: no data from yfinance for TRON.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:YOII: no data from yfinance for YOII.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BINO: no data from yfinance for BINO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PEHA: no data from yfinance for PEHA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PART: no data from yfinance for PART.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SOLA: no data from yfinance for SOLA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DKHH: no data from yfinance for DKHH.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PJHB: no data from yfinance for PJHB.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NAIK: no data from yfinance for NAIK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HAJJ: no data from yfinance for HAJJ.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TFAS: no data from yfinance for TFAS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:VTNY: no data from yfinance for VTNY.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RELF: no data from yfinance for RELF.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:IOTF: no data from yfinance for IOTF.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CGAS: no data from yfinance for CGAS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BPTR: no data from yfinance for BPTR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KBAG: no data from yfinance for KBAG.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:IKPM: no data from yfinance for IKPM.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:REAL: no data from yfinance for REAL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BAIK: no data from yfinance for BAIK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SAPX: no data from yfinance for SAPX.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BOBA: no data from yfinance for BOBA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BEER: no data from yfinance for BEER.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MANG: no data from yfinance for MANG.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WGSH: no data from yfinance for WGSH.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PRDL: no data from yfinance for PRDL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CAKK: no data from yfinance for CAKK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PURA: no data from yfinance for PURA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ASHA: no data from yfinance for ASHA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MAXI: no data from yfinance for MAXI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TAMA: no data from yfinance for TAMA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NTBK: no data from yfinance for NTBK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MCAS: only 40 1d bars since 2009-01-01 (need at least 200)
- IDX:OBAT: no data from yfinance for OBAT.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HELI: no data from yfinance for HELI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ACRO: no data from yfinance for ACRO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ZYRX: no data from yfinance for ZYRX.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ITIC: no data from yfinance for ITIC.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SAGE: no data from yfinance for SAGE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NPGF: no data from yfinance for NPGF.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AYLS: no data from yfinance for AYLS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TRJA: no data from yfinance for TRJA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:EPAC: no data from yfinance for EPAC.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SLIS: no data from yfinance for SLIS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:FWCT: no data from yfinance for FWCT.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GRPM: no data from yfinance for GRPM.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DADA: no data from yfinance for DADA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DIVA: no data from yfinance for DIVA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GPSO: no data from yfinance for GPSO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ATLA: no data from yfinance for ATLA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NINE: no data from yfinance for NINE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:LUCY: no data from yfinance for LUCY.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:FIRE: only 131 1d bars since 2009-01-01 (need at least 200)
- IDX:KLIN: no data from yfinance for KLIN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PAMG: no data from yfinance for PAMG.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KAQI: no data from yfinance for KAQI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PTMP: no data from yfinance for PTMP.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BAUT: no data from yfinance for BAUT.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:OBMD: no data from yfinance for OBMD.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NASI: no data from yfinance for NASI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:LAND: no data from yfinance for LAND.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:YELO: no data from yfinance for YELO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:DFAM: no data from yfinance for DFAM.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WOWS: no data from yfinance for WOWS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MSIE: no data from yfinance for MSIE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:FLMC: no data from yfinance for FLMC.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:OILS: no data from yfinance for OILS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PURI: no data from yfinance for PURI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AMMS: no data from yfinance for AMMS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:NANO: no data from yfinance for NANO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:LABA: no data from yfinance for LABA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ESIP: no data from yfinance for ESIP.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ENZO: no data from yfinance for ENZO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:JAYA: no data from yfinance for JAYA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SBMA: no data from yfinance for SBMA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ISEA: no data from yfinance for ISEA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MEDS: no data from yfinance for MEDS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BAPI: no data from yfinance for BAPI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:LAJU: no data from yfinance for LAJU.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RGAS: no data from yfinance for RGAS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:GRPH: no data from yfinance for GRPH.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SMKM: no data from yfinance for SMKM.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:OLIV: no data from yfinance for OLIV.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MERI: no data from yfinance for MERI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PPRI: no data from yfinance for PPRI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SICO: no data from yfinance for SICO.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TOOL: no data from yfinance for TOOL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WINR: no data from yfinance for WINR.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CHEM: no data from yfinance for CHEM.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KKES: no data from yfinance for KKES.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:JAST: no data from yfinance for JAST.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KUAS: no data from yfinance for KUAS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PCAR: only 1 1d bars since 2009-01-01 (need at least 200)
- IDX:SNLK: no data from yfinance for SNLK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:OPMS: no data from yfinance for OPMS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:ISAP: no data from yfinance for ISAP.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KIOS: only 51 1d bars since 2009-01-01 (need at least 200)
- IDX:KRYA: no data from yfinance for KRYA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RUNS: no data from yfinance for RUNS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:MPOW: only 118 1d bars since 2009-01-01 (need at least 200)
- IDX:LUCK: no data from yfinance for LUCK.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:KJEN: no data from yfinance for KJEN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:TNCA: no data from yfinance for TNCA.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:IKAN: no data from yfinance for IKAN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:RCCC: no data from yfinance for RCCC.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:HDIT: no data from yfinance for HDIT.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:SPRE: no data from yfinance for SPRE.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:LMAX: no data from yfinance for LMAX.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BRRC: no data from yfinance for BRRC.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:LOPI: no data from yfinance for LOPI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:PLAN: no data from yfinance for PLAN.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:AEGS: no data from yfinance for AEGS.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:WIDI: no data from yfinance for WIDI.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:BMBL: no data from yfinance for BMBL.JK 1d (Data doesn't exist for startDate = 1230742800, endDate = 1514739600). Note: intraday history is limited (≈60 days below 1h, ≈730 days for 1h)
- IDX:CLEO: only 155 1d bars since 2009-01-01 (need at least 200)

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
