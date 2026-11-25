---
type: backtest
strategy: "[[IDX Calm Uptrend]]"
symbols: [IDX LQ45]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 IDX Calm Uptrend IDX LQ45 swing

**Pooled result: works on 12 of 30 stocks with trades (45 tested); pooled OOS expectancy +0.07R over 101 trades: positive but below the gates (needs 0.15R and profit factor 1.3)**

Spec `strategies/idx-calm-uptrend.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 60 trading days)) · universe LQ45, 45 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 30 / 12 |
| Positive share of stocks with trades | 40.0% |
| Median OOS expectancy (R) | -0.215 |
| Pooled OOS trades | 101 |
| Pooled OOS expectancy (R) | 0.070 |
| Pooled OOS win rate | 17.8% |
| Pooled OOS profit factor (in R) | 1.19 |

## Pooled gates (`config/risk.yaml → backtest_gates`; the drawdown, OOS/IS and 2x-cost gates belong to one equity curve, see each stock's own result)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 101 | ✅ |
| min_profit_factor | 1.30 | 1.19 | ❌ |
| min_expectancy_r | 0.15 | 0.07 | ❌ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:HRTA | 3 | 33.3 | 9.25 | 2.249 |
| IDX:ADRO | 7 | 42.9 | 3.70 | 0.825 |
| IDX:ASII | 4 | 25.0 | 2.96 | 0.722 |
| IDX:EXCL | 10 | 10.0 | 1.83 | 0.178 |
| IDX:PGAS | 5 | 20.0 | 1.35 | 0.165 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:AKRA | 6 | 0.0 | 0.00 | -0.716 |
| IDX:BBNI | 3 | 0.0 | 0.00 | -0.501 |
| IDX:MEDC | 4 | 0.0 | 0.00 | -0.448 |
| IDX:JPFA | 3 | 0.0 | 0.00 | -0.440 |
| IDX:ITMG | 4 | 0.0 | 0.00 | -0.406 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 466 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-AADI__1d` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 1172 | 0 |  |  |  | -0.316 | 0.00 | 0.0 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-ADMR__1d` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 2179 | 7 | 42.9 | 3.70 | 0.825 | 0.033 | 5.58 | -2.4 | 5/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-ADRO__1d` |
| IDX:AKRA | AKR Corporindo Tbk. | 2180 | 6 | 0.0 | 0.00 | -0.716 | 0.145 | -2.88 | -5.0 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-AKRA__1d` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-AMMN__1d` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 2180 | 2 | 50.0 | 37.35 | 0.612 | -0.277 | 1.22 | -2.2 | 3/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-AMRT__1d` |
| IDX:ANTM | Aneka Tambang Tbk. | 2180 | 0 |  |  |  | -0.499 | 0.00 | 0.0 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-ANTM__1d` |
| IDX:ASII | Astra International Tbk. | 2179 | 4 | 25.0 | 2.96 | 0.722 | -0.076 | 2.77 | -2.0 | 4/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-ASII__1d` |
| IDX:BBCA | Bank Central Asia Tbk. | 2180 | 1 | 0.0 | 0.00 | -0.378 | -0.214 | -0.37 | -1.4 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-BBCA__1d` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 2180 | 3 | 0.0 | 0.00 | -0.501 | 0.278 | -1.48 | -1.8 | 2/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-BBNI__1d` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 2180 | 0 |  |  |  | -0.190 | 0.00 | 0.0 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-BBRI__1d` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 2180 | 5 | 20.0 | 0.31 | -0.156 | -0.489 | -0.77 | -2.9 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-BBTN__1d` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.430 | -0.045 | -1.98 | -2.9 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-BMRI__1d` |
| IDX:BRPT | Barito Pacific Tbk. | 2180 | 0 |  |  |  | 7.364 | 0.00 | 0.0 | 2/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-BRPT__1d` |
| IDX:BUMI | Bumi Resources Tbk. | 2180 | 1 | 100.0 |  | 4.454 | -0.470 | 4.45 | -7.8 | 4/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-BUMI__1d` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 2179 | 0 |  |  |  | -0.301 | 0.00 | 0.0 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-CPIN__1d` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 880 | 0 |  |  |  | 2.814 | 0.95 | -1.3 | 2/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-CUAN__1d` |
| IDX:DEWA | Darma Henwa Tbk. | 2180 | 4 | 25.0 | 0.75 | -0.065 |  | -0.27 | -1.5 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-DEWA__1d` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 2180 | 1 | 0.0 | 0.00 | -0.415 | 0.172 | -0.41 | -0.8 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-EMTK__1d` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 2179 | 8 | 0.0 | 0.00 | -0.386 | -0.141 | -3.04 | -3.1 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-ESSA__1d` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 2180 | 10 | 10.0 | 1.83 | 0.178 | -0.102 | 1.72 | -2.6 | 3/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-EXCL__1d` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 1105 | 0 |  |  |  | -0.575 | 0.00 | 0.0 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-GOTO__1d` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 2179 | 3 | 33.3 | 9.25 | 2.249 | 1.611 | 6.69 | -4.7 | 5/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-HRTA__1d` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 2179 | 2 | 50.0 | 0.98 | -0.005 | 0.035 | -0.01 | -1.1 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-ICBP__1d` |
| IDX:INCO | Vale Indonesia Tbk. | 2179 | 1 | 100.0 |  | 0.781 | -0.312 | 0.76 | -1.1 | 3/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-INCO__1d` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 2180 | 1 | 0.0 | 0.00 | -0.786 | -0.271 | -0.75 | -1.0 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-INDF__1d` |
| IDX:INDY | Indika Energy Tbk. | 2180 | 0 |  |  |  | -0.207 | 0.00 | 0.0 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-INDY__1d` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 2179 | 4 | 25.0 | 1.21 | 0.052 | 0.032 | 0.21 | -3.2 | 2/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-INKP__1d` |
| IDX:ISAT | Indosat Tbk. | 2180 | 1 | 0.0 | 0.00 | -0.562 | 0.301 | 0.26 | -2.3 | 2/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-ISAT__1d` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 2180 | 4 | 0.0 | 0.00 | -0.406 | 1.276 | -1.57 | -2.3 | 2/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-ITMG__1d` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 2180 | 3 | 0.0 | 0.00 | -0.440 | -0.030 | -1.31 | -1.3 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-JPFA__1d` |
| IDX:KLBF | Kalbe Farma Tbk. | 2180 | 2 | 0.0 | 0.00 | -0.647 | -0.294 | -1.28 | -1.3 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-KLBF__1d` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 2179 | 1 | 0.0 | 0.00 | -0.976 | -0.096 | -1.08 | -1.4 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-MAPI__1d` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 854 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-MBMA__1d` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 2180 | 6 | 0.0 | 0.00 | -0.360 | 2.239 | -2.11 | -2.8 | 2/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-MDKA__1d` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 2180 | 4 | 0.0 | 0.00 | -0.448 | 0.038 | -0.48 | -3.9 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-MEDC__1d` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 858 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-NCKL__1d` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 2179 | 5 | 20.0 | 1.35 | 0.165 | -0.463 | 0.78 | -3.1 | 3/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-PGAS__1d` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 888 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-PGEO__1d` |
| IDX:PTBA | Bukit Asam Tbk. | 2179 | 0 |  |  |  | -0.114 | 0.00 | 0.0 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-PTBA__1d` |
| IDX:SCMA | Surya Citra Media Tbk. | 2180 | 0 |  |  |  | -0.510 | 0.00 | 0.0 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-SCMA__1d` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 2179 | 3 | 33.3 | 1.31 | 0.135 | -0.251 | -0.74 | -2.6 | 2/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-TLKM__1d` |
| IDX:UNTR | United Tractors Tbk. | 2179 | 3 | 33.3 | 0.94 | 0.001 | 0.195 | -0.05 | -2.7 | 2/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-UNTR__1d` |
| IDX:UNVR | Unilever Indonesia Tbk. | 2180 | 2 | 50.0 | 11.33 | 2.720 | -0.553 | 5.33 | -1.3 | 3/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-UNVR__1d` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 1420 | 3 | 33.3 | 0.19 | -0.273 | -0.165 | -0.78 | -1.1 | 1/6 | iterate | `batch.62dfaa76a7d2.idx-calm-uptrend__IDX-WIFI__1d` |

## Caveats

- **Survivorship bias.** LQ45 is today's member list (config/universe/lq45.csv). Stocks that fell out of the index, were suspended or delisted are not here, so past results are biased upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 45 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
