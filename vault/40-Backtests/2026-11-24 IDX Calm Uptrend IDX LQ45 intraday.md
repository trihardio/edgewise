---
type: backtest
strategy: "[[IDX Calm Uptrend]]"
symbols: [IDX LQ45]
timeframe: 1h
period: 2024-12-05 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 IDX Calm Uptrend IDX LQ45 intraday

**Pooled result: works on 17 of 44 stocks with trades (45 tested); pooled OOS expectancy -0.14R over 282 trades: no edge**

Spec `strategies/idx-calm-uptrend.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 3 trading days)) · universe LQ45, 45 stocks · data from 2024-12-05 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 44 / 17 |
| Positive share of stocks with trades | 38.6% |
| Median OOS expectancy (R) | -0.126 |
| Pooled OOS trades | 282 |
| Pooled OOS expectancy (R) | -0.139 |
| Pooled OOS win rate | 24.8% |
| Pooled OOS profit factor (in R) | 0.64 |

## Pooled gates (`config/risk.yaml → backtest_gates`; the drawdown, OOS/IS and 2x-cost gates belong to one equity curve, see each stock's own result)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 282 | ✅ |
| min_profit_factor | 1.30 | 0.64 | ❌ |
| min_expectancy_r | 0.15 | -0.14 | ❌ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:DEWA | 5 | 60.0 | 4.05 | 0.929 |
| IDX:ICBP | 6 | 50.0 | 1.74 | 0.396 |
| IDX:HRTA | 5 | 20.0 | 2.27 | 0.310 |
| IDX:MEDC | 5 | 40.0 | 2.35 | 0.307 |
| IDX:ESSA | 4 | 25.0 | 2.25 | 0.303 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:AMRT | 9 | 0.0 | 0.00 | -0.643 |
| IDX:BMRI | 4 | 25.0 | 0.10 | -0.617 |
| IDX:MAPI | 16 | 6.2 | 0.02 | -0.594 |
| IDX:EXCL | 5 | 0.0 | 0.00 | -0.589 |
| IDX:WIFI | 7 | 0.0 | 0.00 | -0.503 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 3128 | 4 | 25.0 | 0.49 | -0.330 | -0.188 | -0.86 | -2.1 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-AADI__1h` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 3132 | 6 | 50.0 | 0.70 | -0.105 | -0.046 | -0.66 | -2.7 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-ADMR__1h` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 3132 | 8 | 37.5 | 1.90 | 0.221 | -0.032 | 1.23 | -1.2 | 3/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-ADRO__1h` |
| IDX:AKRA | AKR Corporindo Tbk. | 3128 | 10 | 20.0 | 0.63 | -0.183 | -0.088 | -2.15 | -2.6 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-AKRA__1h` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 3132 | 2 | 0.0 | 0.00 | -0.665 | -0.125 | -1.32 | -1.7 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-AMMN__1h` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 3130 | 9 | 0.0 | 0.00 | -0.643 | -0.083 | -4.92 | -4.9 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-AMRT__1h` |
| IDX:ANTM | Aneka Tambang Tbk. | 3133 | 2 | 0.0 | 0.00 | -0.629 | -0.353 | -1.02 | -1.6 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-ANTM__1h` |
| IDX:ASII | Astra International Tbk. | 3130 | 4 | 25.0 | 0.96 | -0.036 | -0.351 | -0.04 | -1.2 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-ASII__1h` |
| IDX:BBCA | Bank Central Asia Tbk. | 3136 | 13 | 23.1 | 0.65 | -0.127 | -0.230 | -1.11 | -2.8 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-BBCA__1h` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 3133 | 10 | 30.0 | 1.18 | 0.049 | -0.115 | 0.43 | -1.3 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-BBNI__1h` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 3134 | 10 | 40.0 | 0.85 | 0.025 | -0.529 | -0.38 | -1.7 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-BBRI__1h` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 3134 | 8 | 37.5 | 0.72 | -0.125 | -0.342 | -0.53 | -1.9 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-BBTN__1h` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 3133 | 4 | 25.0 | 0.10 | -0.617 | -0.462 | -1.26 | -1.3 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-BMRI__1h` |
| IDX:BRPT | Barito Pacific Tbk. | 3131 | 6 | 33.3 | 0.98 | -0.005 | -0.267 | -0.05 | -2.1 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-BRPT__1h` |
| IDX:BUMI | Bumi Resources Tbk. | 3133 | 5 | 40.0 | 1.04 | 0.021 | 0.719 | 0.08 | -1.5 | 2/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-BUMI__1h` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 3129 | 1 | 0.0 | 0.00 | -0.698 | -0.267 | -0.54 | -0.5 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-CPIN__1h` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 3131 | 5 | 20.0 | 4.61 | 0.298 | 0.898 | 1.48 | -2.0 | 4/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-CUAN__1h` |
| IDX:DEWA | Darma Henwa Tbk. | 3127 | 5 | 60.0 | 4.05 | 0.929 | 0.304 | 4.62 | -1.3 | 5/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-DEWA__1h` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 3131 | 2 | 0.0 | 0.00 | -0.505 | -0.108 | -1.01 | -1.1 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-EMTK__1h` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 3128 | 4 | 25.0 | 2.25 | 0.303 | 0.073 | 1.19 | -0.7 | 5/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-ESSA__1h` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 3130 | 5 | 0.0 | 0.00 | -0.589 | -0.317 | -2.54 | -2.5 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-EXCL__1h` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 3133 | 1 | 0.0 | 0.00 | -0.368 | -0.184 | -0.37 | -0.7 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-GOTO__1h` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 3129 | 5 | 20.0 | 2.27 | 0.310 | 0.602 | 1.46 | -1.4 | 5/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-HRTA__1h` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 3131 | 6 | 50.0 | 1.74 | 0.396 | -0.660 | 0.91 | -1.3 | 3/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-ICBP__1h` |
| IDX:INCO | Vale Indonesia Tbk. | 3131 | 6 | 16.7 | 0.12 | -0.450 | 0.232 | -2.13 | -2.3 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-INCO__1h` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 3128 | 12 | 16.7 | 0.31 | -0.327 | -0.219 | -2.32 | -2.3 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-INDF__1h` |
| IDX:INDY | Indika Energy Tbk. | 3130 | 5 | 60.0 | 1.39 | 0.073 | -0.272 | 0.36 | -2.5 | 2/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-INDY__1h` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 3131 | 12 | 33.3 | 1.25 | 0.022 | -0.338 | 0.56 | -1.5 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-INKP__1h` |
| IDX:ISAT | Indosat Tbk. | 3128 | 7 | 14.3 | 0.21 | -0.395 | -0.058 | -2.66 | -3.7 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-ISAT__1h` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 3128 | 7 | 42.9 | 0.68 | -0.141 | -2.070 | -0.28 | -1.7 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-ITMG__1h` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 3127 | 13 | 30.8 | 1.39 | 0.072 | -0.287 | 0.74 | -1.3 | 2/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-JPFA__1h` |
| IDX:KLBF | Kalbe Farma Tbk. | 3130 | 9 | 22.2 | 0.05 | -0.357 | -0.169 | -3.07 | -3.5 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-KLBF__1h` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 3128 | 16 | 6.2 | 0.02 | -0.594 | -0.098 | -3.81 | -3.8 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-MAPI__1h` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 3130 | 5 | 40.0 | 1.69 | 0.165 | 0.391 | 0.81 | -1.2 | 4/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-MBMA__1h` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 3129 | 4 | 25.0 | 1.48 | 0.115 | 0.067 | 0.39 | -1.6 | 3/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-MDKA__1h` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 3132 | 5 | 40.0 | 2.35 | 0.307 | 0.828 | 1.90 | -1.5 | 4/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-MEDC__1h` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 3130 | 6 | 16.7 | 0.10 | -0.356 | -0.155 | -2.03 | -2.4 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-NCKL__1h` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 3128 | 9 | 22.2 | 0.15 | -0.450 | -0.117 | -2.47 | -3.5 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-PGAS__1h` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 3125 | 9 | 11.1 | 0.51 | -0.112 | 1.399 | -1.15 | -2.0 | 2/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-PGEO__1h` |
| IDX:PTBA | Bukit Asam Tbk. | 3127 | 0 |  |  |  | 0.287 | 0.00 | 0.0 | 2/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-PTBA__1h` |
| IDX:SCMA | Surya Citra Media Tbk. | 3130 | 4 | 0.0 | 0.00 | -0.166 | 0.303 | -0.66 | -1.4 | 2/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-SCMA__1h` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 3130 | 2 | 50.0 | 1.26 | 0.043 | 0.319 | 0.18 | -1.3 | 2/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-TLKM__1h` |
| IDX:UNTR | United Tractors Tbk. | 3128 | 1 | 100.0 |  | 2.710 | -0.420 | 1.83 | -0.2 | 3/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-UNTR__1h` |
| IDX:UNVR | Unilever Indonesia Tbk. | 3128 | 8 | 12.5 | 0.08 | -0.401 | -0.038 | -2.33 | -2.5 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-UNVR__1h` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 3094 | 7 | 0.0 | 0.00 | -0.503 | 0.531 | -3.25 | -3.9 | 1/6 | iterate | `batch.1ae5c844beb6.idx-calm-uptrend__IDX-WIFI__1h` |

## Caveats

- **Survivorship bias.** LQ45 is today's member list (config/universe/lq45.csv). Stocks that fell out of the index, were suspended or delisted are not here, so past results are biased upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 45 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1h bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
