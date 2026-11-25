---
type: backtest
strategy: "[[EMA Pullback (example)]]"
symbols: [IDX LQ45]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 EMA Pullback (example) IDX LQ45 swing

**Pooled result: works on 12 of 45 stocks with trades (45 tested); pooled OOS expectancy -0.21R over 525 trades: no edge**

Spec `strategies/examples/ema-pullback.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 60 trading days)) · universe LQ45, 45 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 45 / 12 |
| Positive share of stocks with trades | 26.7% |
| Median OOS expectancy (R) | -0.309 |
| Pooled OOS trades | 525 |
| Pooled OOS expectancy (R) | -0.211 |
| Pooled OOS win rate | 25.1% |
| Pooled OOS profit factor (in R) | 0.69 |

## Pooled gates (`config/risk.yaml → backtest_gates`; the drawdown, OOS/IS and 2x-cost gates belong to one equity curve, see each stock's own result)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 525 | ✅ |
| min_profit_factor | 1.30 | 0.69 | ❌ |
| min_expectancy_r | 0.15 | -0.21 | ❌ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:UNVR | 4 | 75.0 | 5.09 | 1.154 |
| IDX:UNTR | 16 | 50.0 | 2.72 | 0.574 |
| IDX:WIFI | 10 | 40.0 | 2.40 | 0.454 |
| IDX:DEWA | 18 | 44.4 | 1.77 | 0.383 |
| IDX:SCMA | 9 | 44.4 | 1.71 | 0.274 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:AADI | 3 | 0.0 | 0.00 | -0.961 |
| IDX:BBRI | 5 | 0.0 | 0.00 | -0.906 |
| IDX:AKRA | 16 | 6.2 | 0.11 | -0.877 |
| IDX:BBNI | 12 | 8.3 | 0.16 | -0.852 |
| IDX:AMMN | 4 | 0.0 | 0.00 | -0.781 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 466 | 3 | 0.0 | 0.00 | -0.961 | -0.725 | -4.16 | -4.5 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-AADI__1d` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 1172 | 10 | 10.0 | 0.25 | -0.570 | -0.627 | -5.56 | -5.6 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-ADMR__1d` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 2179 | 23 | 39.1 | 1.44 | 0.253 | 0.009 | 5.74 | -7.5 | 5/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-ADRO__1d` |
| IDX:AKRA | AKR Corporindo Tbk. | 2180 | 16 | 6.2 | 0.11 | -0.877 | -0.020 | -11.49 | -13.2 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-AKRA__1d` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 808 | 4 | 0.0 | 0.00 | -0.781 | -0.792 | -2.98 | -3.0 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-AMMN__1d` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 2180 | 9 | 22.2 | 0.72 | -0.146 | -0.278 | -1.35 | -5.7 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-AMRT__1d` |
| IDX:ANTM | Aneka Tambang Tbk. | 2180 | 14 | 14.3 | 0.34 | -0.524 | -0.131 | -7.11 | -7.1 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-ANTM__1d` |
| IDX:ASII | Astra International Tbk. | 2179 | 11 | 36.4 | 1.18 | 0.109 | -0.397 | 1.08 | -5.6 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-ASII__1d` |
| IDX:BBCA | Bank Central Asia Tbk. | 2180 | 13 | 15.4 | 0.32 | -0.641 | 0.075 | -7.99 | -9.8 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-BBCA__1d` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 2180 | 12 | 8.3 | 0.16 | -0.852 | 0.069 | -9.72 | -11.1 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-BBNI__1d` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 2180 | 5 | 0.0 | 0.00 | -0.906 | -0.167 | -4.41 | -4.4 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-BBRI__1d` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 2180 | 18 | 33.3 | 0.81 | -0.129 | -0.488 | -2.42 | -6.1 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-BBTN__1d` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 2180 | 11 | 18.2 | 0.42 | -0.473 | 0.086 | -5.08 | -6.9 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-BMRI__1d` |
| IDX:BRPT | Barito Pacific Tbk. | 2180 | 11 | 9.1 | 0.21 | -0.653 | -0.206 | -6.87 | -6.9 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-BRPT__1d` |
| IDX:BUMI | Bumi Resources Tbk. | 2180 | 8 | 37.5 | 1.17 | 0.116 | 0.373 | 0.85 | -3.2 | 2/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-BUMI__1d` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 2179 | 13 | 15.4 | 0.19 | -0.628 | -0.411 | -7.84 | -9.1 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-CPIN__1d` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 880 | 2 | 50.0 | 2.50 | 0.592 | 0.317 | 1.16 | -0.8 | 5/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-CUAN__1d` |
| IDX:DEWA | Darma Henwa Tbk. | 2180 | 18 | 44.4 | 1.77 | 0.383 | 0.368 | 6.92 | -3.1 | 5/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-DEWA__1d` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 2180 | 11 | 27.3 | 0.84 | -0.098 | 0.494 | -1.14 | -3.8 | 2/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-EMTK__1d` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 2179 | 15 | 20.0 | 0.49 | -0.399 | -0.280 | -5.89 | -6.1 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-ESSA__1d` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 2180 | 17 | 17.6 | 0.63 | -0.189 | -0.181 | -3.23 | -7.7 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-EXCL__1d` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 1105 | 2 | 0.0 | 0.00 | -0.385 | -0.181 | -0.77 | -2.0 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-GOTO__1d` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 2179 | 24 | 25.0 | 0.73 | -0.166 | -0.342 | -4.11 | -6.5 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-HRTA__1d` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 2179 | 3 | 33.3 | 1.42 | 0.188 | -0.318 | -0.18 | -2.6 | 3/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-ICBP__1d` |
| IDX:INCO | Vale Indonesia Tbk. | 2179 | 10 | 30.0 | 0.94 | -0.028 | -0.171 | -0.37 | -3.1 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-INCO__1d` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 2180 | 14 | 28.6 | 0.87 | -0.074 | -0.478 | -1.12 | -5.2 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-INDF__1d` |
| IDX:INDY | Indika Energy Tbk. | 2180 | 16 | 18.8 | 0.44 | -0.445 | 0.300 | -7.00 | -8.2 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-INDY__1d` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 2179 | 11 | 36.4 | 1.53 | 0.250 | -0.298 | 2.51 | -3.3 | 3/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-INKP__1d` |
| IDX:ISAT | Indosat Tbk. | 2180 | 14 | 28.6 | 0.81 | -0.126 | 0.260 | -1.81 | -7.0 | 2/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-ISAT__1d` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 2180 | 16 | 25.0 | 0.53 | -0.356 | 0.044 | -5.76 | -8.3 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-ITMG__1d` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 2180 | 22 | 22.7 | 0.58 | -0.309 | -0.523 | -6.70 | -7.2 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-JPFA__1d` |
| IDX:KLBF | Kalbe Farma Tbk. | 2180 | 7 | 14.3 | 0.40 | -0.385 | -0.361 | -2.68 | -3.3 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-KLBF__1d` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 2179 | 11 | 18.2 | 0.36 | -0.591 | -0.107 | -6.57 | -7.1 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-MAPI__1d` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 854 | 6 | 16.7 | 0.48 | -0.346 | 0.447 | -0.87 | -2.9 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-MBMA__1d` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 2180 | 17 | 17.6 | 0.49 | -0.357 | 0.002 | -5.93 | -6.4 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-MDKA__1d` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 2180 | 17 | 11.8 | 0.26 | -0.608 | -0.291 | -9.88 | -10.1 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-MEDC__1d` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 858 | 3 | 0.0 | 0.00 | -0.736 | 1.155 | -2.08 | -2.5 | 2/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-NCKL__1d` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 2179 | 18 | 44.4 | 1.44 | 0.230 | -0.411 | 4.03 | -5.8 | 3/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-PGAS__1d` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 888 | 1 | 0.0 | 0.00 | -1.108 | -0.146 | -1.11 | -1.7 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-PGEO__1d` |
| IDX:PTBA | Bukit Asam Tbk. | 2179 | 19 | 26.3 | 0.71 | -0.203 | -0.116 | -4.29 | -6.5 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-PTBA__1d` |
| IDX:SCMA | Surya Citra Media Tbk. | 2180 | 9 | 44.4 | 1.71 | 0.274 | -0.626 | 2.42 | -2.0 | 3/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-SCMA__1d` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 2179 | 11 | 27.3 | 0.73 | -0.186 | -0.347 | -2.13 | -3.1 | 1/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-TLKM__1d` |
| IDX:UNTR | United Tractors Tbk. | 2179 | 16 | 50.0 | 2.72 | 0.574 | -0.390 | 9.29 | -2.7 | 3/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-UNTR__1d` |
| IDX:UNVR | Unilever Indonesia Tbk. | 2180 | 4 | 75.0 | 5.09 | 1.154 | -0.636 | 4.65 | -2.0 | 3/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-UNVR__1d` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 1420 | 10 | 40.0 | 2.40 | 0.454 | 0.688 | 4.51 | -2.6 | 5/6 | iterate | `batch.57d34fceca6c.ema-pullback-example__IDX-WIFI__1d` |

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
