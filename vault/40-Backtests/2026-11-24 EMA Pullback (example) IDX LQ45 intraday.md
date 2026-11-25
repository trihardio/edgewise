---
type: backtest
strategy: "[[EMA Pullback (example)]]"
symbols: [IDX LQ45]
timeframe: 1h
period: 2024-12-05 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 EMA Pullback (example) IDX LQ45 intraday

**Pooled result: works on 7 of 45 stocks with trades (45 tested); pooled OOS expectancy -0.43R over 530 trades: no edge**

Spec `strategies/examples/ema-pullback.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 3 trading days)) · universe LQ45, 45 stocks · data from 2024-12-05 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 45 / 7 |
| Positive share of stocks with trades | 15.6% |
| Median OOS expectancy (R) | -0.432 |
| Pooled OOS trades | 530 |
| Pooled OOS expectancy (R) | -0.425 |
| Pooled OOS win rate | 26.2% |
| Pooled OOS profit factor (in R) | 0.46 |

## Pooled gates (`config/risk.yaml → backtest_gates`; the drawdown, OOS/IS and 2x-cost gates belong to one equity curve, see each stock's own result)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 530 | ✅ |
| min_profit_factor | 1.30 | 0.46 | ❌ |
| min_expectancy_r | 0.15 | -0.42 | ❌ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BUMI | 7 | 57.1 | 2.67 | 0.650 |
| IDX:DEWA | 10 | 40.0 | 1.58 | 0.280 |
| IDX:CUAN | 8 | 37.5 | 1.64 | 0.273 |
| IDX:ICBP | 11 | 54.5 | 1.46 | 0.239 |
| IDX:ADMR | 11 | 45.5 | 1.23 | 0.157 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:EXCL | 5 | 0.0 | 0.00 | -1.157 |
| IDX:MAPI | 22 | 9.1 | 0.04 | -1.149 |
| IDX:SCMA | 5 | 0.0 | 0.00 | -1.074 |
| IDX:NCKL | 10 | 0.0 | 0.00 | -1.036 |
| IDX:EMTK | 4 | 0.0 | 0.00 | -0.936 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 3128 | 19 | 42.1 | 0.84 | -0.102 | -0.201 | -2.07 | -7.0 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-AADI__1h` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 3132 | 11 | 45.5 | 1.23 | 0.157 | -0.199 | 1.63 | -3.6 | 2/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-ADMR__1h` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 3132 | 16 | 25.0 | 0.42 | -0.432 | -0.423 | -6.75 | -7.4 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-ADRO__1h` |
| IDX:AKRA | AKR Corporindo Tbk. | 3128 | 14 | 28.6 | 0.47 | -0.365 | 0.017 | -6.64 | -6.9 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-AKRA__1h` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 3132 | 9 | 22.2 | 0.45 | -0.442 | 0.113 | -3.95 | -7.3 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-AMMN__1h` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 3130 | 14 | 7.1 | 0.05 | -0.899 | 0.032 | -11.87 | -12.4 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-AMRT__1h` |
| IDX:ANTM | Aneka Tambang Tbk. | 3133 | 8 | 12.5 | 0.24 | -0.692 | -0.408 | -5.42 | -7.0 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-ANTM__1h` |
| IDX:ASII | Astra International Tbk. | 3130 | 18 | 16.7 | 0.19 | -0.782 | -0.777 | -13.17 | -15.0 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-ASII__1h` |
| IDX:BBCA | Bank Central Asia Tbk. | 3136 | 21 | 23.8 | 0.44 | -0.415 | 0.803 | -8.45 | -13.7 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-BBCA__1h` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 3133 | 12 | 25.0 | 0.59 | -0.277 | -0.817 | -3.32 | -6.7 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-BBNI__1h` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 3134 | 15 | 46.7 | 0.53 | -0.332 | -0.402 | -4.94 | -8.0 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-BBRI__1h` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 3134 | 14 | 21.4 | 0.19 | -0.596 | -0.367 | -8.06 | -8.4 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-BBTN__1h` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 3133 | 10 | 30.0 | 0.37 | -0.512 | -0.678 | -5.16 | -5.9 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-BMRI__1h` |
| IDX:BRPT | Barito Pacific Tbk. | 3131 | 13 | 15.4 | 0.26 | -0.604 | -0.022 | -7.60 | -7.6 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-BRPT__1h` |
| IDX:BUMI | Bumi Resources Tbk. | 3133 | 7 | 57.1 | 2.67 | 0.650 | 0.152 | 4.57 | -1.6 | 5/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-BUMI__1h` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 3129 | 4 | 50.0 | 1.20 | 0.153 | -0.512 | 0.57 | -1.6 | 2/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-CPIN__1h` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 3131 | 8 | 37.5 | 1.64 | 0.273 | -0.179 | 2.14 | -1.5 | 3/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-CUAN__1h` |
| IDX:DEWA | Darma Henwa Tbk. | 3127 | 10 | 40.0 | 1.58 | 0.280 | -0.015 | 2.74 | -4.0 | 3/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-DEWA__1h` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 3131 | 4 | 0.0 | 0.00 | -0.936 | -0.051 | -3.69 | -3.9 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-EMTK__1h` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 3128 | 5 | 20.0 | 0.39 | -0.556 | -0.394 | -2.78 | -3.5 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-ESSA__1h` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 3130 | 5 | 0.0 | 0.00 | -1.157 | -0.610 | -5.63 | -5.6 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-EXCL__1h` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 3133 | 1 | 0.0 | 0.00 | -0.095 | -0.469 | -0.09 | -0.6 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-GOTO__1h` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 3129 | 6 | 33.3 | 0.52 | -0.384 | 0.371 | -2.31 | -3.2 | 2/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-HRTA__1h` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 3131 | 11 | 54.5 | 1.46 | 0.239 | -0.273 | 2.56 | -2.1 | 3/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-ICBP__1h` |
| IDX:INCO | Vale Indonesia Tbk. | 3131 | 4 | 50.0 | 0.95 | -0.021 | -0.029 | -1.24 | -2.1 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-INCO__1h` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 3128 | 21 | 28.6 | 0.53 | -0.344 | -0.265 | -7.05 | -8.5 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-INDF__1h` |
| IDX:INDY | Indika Energy Tbk. | 3130 | 13 | 38.5 | 1.05 | 0.040 | -0.415 | 0.43 | -2.5 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-INDY__1h` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 3131 | 14 | 35.7 | 0.77 | -0.137 | -0.625 | -2.01 | -8.0 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-INKP__1h` |
| IDX:ISAT | Indosat Tbk. | 3128 | 14 | 28.6 | 0.58 | -0.293 | -0.203 | -4.10 | -4.7 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-ISAT__1h` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 3128 | 20 | 35.0 | 0.50 | -0.433 | -0.803 | -7.52 | -10.8 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-ITMG__1h` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 3127 | 15 | 33.3 | 0.60 | -0.249 | 0.059 | -3.75 | -5.3 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-JPFA__1h` |
| IDX:KLBF | Kalbe Farma Tbk. | 3130 | 14 | 21.4 | 0.23 | -0.553 | -0.362 | -7.51 | -8.3 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-KLBF__1h` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 3128 | 22 | 9.1 | 0.04 | -1.149 | -0.531 | -17.11 | -17.9 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-MAPI__1h` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 3130 | 7 | 14.3 | 0.38 | -0.490 | -0.072 | -3.42 | -6.6 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-MBMA__1h` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 3129 | 9 | 33.3 | 0.76 | -0.179 | 0.293 | -1.66 | -4.7 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-MDKA__1h` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 3132 | 13 | 30.8 | 0.46 | -0.651 | 0.021 | -8.43 | -10.1 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-MEDC__1h` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 3130 | 10 | 0.0 | 0.00 | -1.036 | -0.187 | -9.88 | -10.6 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-NCKL__1h` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 3128 | 15 | 20.0 | 0.24 | -0.706 | 0.003 | -10.12 | -11.5 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-PGAS__1h` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 3125 | 16 | 25.0 | 0.71 | -0.169 | 0.091 | -2.77 | -4.0 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-PGEO__1h` |
| IDX:PTBA | Bukit Asam Tbk. | 3127 | 19 | 15.8 | 0.32 | -0.595 | -0.567 | -10.80 | -10.8 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-PTBA__1h` |
| IDX:SCMA | Surya Citra Media Tbk. | 3130 | 5 | 0.0 | 0.00 | -1.074 | 0.041 | -5.26 | -5.3 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-SCMA__1h` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 3130 | 11 | 18.2 | 0.29 | -0.742 | -0.655 | -7.93 | -10.4 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-TLKM__1h` |
| IDX:UNTR | United Tractors Tbk. | 3128 | 9 | 33.3 | 0.60 | -0.369 | -1.227 | -3.16 | -5.2 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-UNTR__1h` |
| IDX:UNVR | Unilever Indonesia Tbk. | 3128 | 16 | 18.8 | 0.35 | -0.584 | -0.238 | -9.02 | -9.9 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-UNVR__1h` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 3094 | 8 | 12.5 | 0.42 | -0.487 | 0.035 | -3.89 | -7.1 | 1/6 | iterate | `batch.35fd7ad7456d.ema-pullback-example__IDX-WIFI__1h` |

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
