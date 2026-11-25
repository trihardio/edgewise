---
type: backtest
strategy: "[[IDX 52-Week High Hold]]"
symbols: [IDX LQ45]
timeframe: 1d
period: 2023-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 IDX 52-Week High Hold IDX LQ45 swing

**Pooled result: works on 8 of 28 stocks with trades (45 tested); pooled OOS expectancy -0.47R over 39 trades: no edge (thin sample, the gate needs 100 trades)**

Spec `strategies/idx-52w-high-hold.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 60 trading days)) · universe LQ45, 45 stocks · data from 2023-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 28 / 8 |
| Positive share of stocks with trades | 28.6% |
| Median OOS expectancy (R) | -1.030 |
| Pooled OOS trades | 39 |
| Pooled OOS expectancy (R) | -0.473 |
| Pooled OOS win rate | 23.1% |
| Pooled OOS profit factor (in R) | 0.38 |

## Pooled gates (`config/risk.yaml → backtest_gates`; the drawdown, OOS/IS and 2x-cost gates belong to one equity curve, see each stock's own result)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 39 | ❌ |
| min_profit_factor | 1.30 | 0.38 | ❌ |
| min_expectancy_r | 0.15 | -0.47 | ❌ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:UNTR | 3 | 33.3 | 1.72 | 0.248 |
| IDX:ADRO | 3 | 0.0 | 0.00 | -1.049 |
| IDX:AKRA | 4 | 0.0 | 0.00 | -1.170 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 466 | 1 | 0.0 | 0.00 | -1.049 | -0.562 | -2.98 | -3.2 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-AADI__1d` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 926 | 1 | 100.0 |  | 0.278 | -1.038 | 0.27 | -2.2 | 3/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-ADMR__1d` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 926 | 3 | 0.0 | 0.00 | -1.049 | 1.184 | -3.08 | -3.4 | 2/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-ADRO__1d` |
| IDX:AKRA | AKR Corporindo Tbk. | 926 | 4 | 0.0 | 0.00 | -1.170 | -1.072 | -4.57 | -4.6 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-AKRA__1d` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-AMMN__1d` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 926 | 0 |  |  |  | -0.422 | 0.00 | 0.0 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-AMRT__1d` |
| IDX:ANTM | Aneka Tambang Tbk. | 926 | 1 | 0.0 | 0.00 | -1.101 | -1.041 | -1.09 | -3.1 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-ANTM__1d` |
| IDX:ASII | Astra International Tbk. | 926 | 1 | 0.0 | 0.00 | -1.062 | 3.713 | -0.01 | -2.5 | 2/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-ASII__1d` |
| IDX:BBCA | Bank Central Asia Tbk. | 926 | 0 |  |  |  | -0.087 | 0.00 | 0.0 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-BBCA__1d` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 926 | 2 | 0.0 | 0.00 | -0.931 | -1.082 | -1.81 | -1.8 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-BBNI__1d` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 926 | 0 |  |  |  | -1.428 | 0.00 | 0.0 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-BBRI__1d` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 926 | 1 | 0.0 | 0.00 | -1.049 |  | -1.04 | -1.5 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-BBTN__1d` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 926 | 0 |  |  |  | -0.690 | 0.00 | 0.0 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-BMRI__1d` |
| IDX:BRPT | Barito Pacific Tbk. | 926 | 0 |  |  |  | 3.620 | -0.22 | -1.7 | 2/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-BRPT__1d` |
| IDX:BUMI | Bumi Resources Tbk. | 926 | 1 | 100.0 |  | 0.448 |  | 0.45 | -7.6 | 4/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-BUMI__1d` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 926 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-CPIN__1d` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 880 | 0 |  |  |  | -0.289 | -0.44 | -1.2 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-CUAN__1d` |
| IDX:DEWA | Darma Henwa Tbk. | 926 | 0 |  |  |  | 4.113 | 7.48 | -1.8 | 2/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-DEWA__1d` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 926 | 0 |  |  |  | 11.491 | 2.13 | -3.3 | 2/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-EMTK__1d` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 926 | 1 | 0.0 | 0.00 | -1.026 | -0.998 | -1.01 | -1.9 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-ESSA__1d` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 926 | 1 | 100.0 |  | 0.681 | 2.137 | 0.67 | -5.8 | 4/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-EXCL__1d` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 926 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-GOTO__1d` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 926 | 1 | 100.0 |  | 1.594 | 2.307 | 5.19 | -4.5 | 5/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-HRTA__1d` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 926 | 0 |  |  |  | -0.199 | 0.00 | 0.0 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-ICBP__1d` |
| IDX:INCO | Vale Indonesia Tbk. | 926 | 2 | 50.0 | 0.21 | -0.411 |  | -0.56 | -3.7 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-INCO__1d` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 926 | 0 |  |  |  | 0.187 | 0.00 | 0.0 | 2/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-INDF__1d` |
| IDX:INDY | Indika Energy Tbk. | 926 | 1 | 0.0 | 0.00 | -1.207 |  | -1.15 | -1.4 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-INDY__1d` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 926 | 2 | 0.0 | 0.00 | -1.049 |  | -2.02 | -2.7 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-INKP__1d` |
| IDX:ISAT | Indosat Tbk. | 926 | 0 |  |  |  | -0.903 | 0.00 | 0.0 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-ISAT__1d` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 926 | 1 | 0.0 | 0.00 | -0.234 | -1.096 | -0.23 | -5.8 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-ITMG__1d` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 926 | 1 | 0.0 | 0.00 | -1.035 | 0.516 | -1.00 | -1.0 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-JPFA__1d` |
| IDX:KLBF | Kalbe Farma Tbk. | 926 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-KLBF__1d` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 926 | 1 | 100.0 |  | 0.676 |  | 0.67 | -1.4 | 4/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-MAPI__1d` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 854 | 2 | 0.0 | 0.00 | -0.983 | -1.025 | -1.94 | -2.1 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-MBMA__1d` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 926 | 1 | 100.0 |  | 1.582 |  | 1.53 | -2.5 | 4/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-MDKA__1d` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 926 | 1 | 0.0 | 0.00 | -1.043 |  | -1.03 | -1.4 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-MEDC__1d` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 858 | 1 | 0.0 | 0.00 | -0.991 | -1.033 | -2.59 | -2.9 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-NCKL__1d` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 926 | 1 | 100.0 |  | 4.106 | -0.455 | 3.64 | -1.5 | 4/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-PGAS__1d` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 888 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-PGEO__1d` |
| IDX:PTBA | Bukit Asam Tbk. | 926 | 1 | 0.0 | 0.00 | -1.071 | -0.447 | -1.06 | -2.7 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-PTBA__1d` |
| IDX:SCMA | Surya Citra Media Tbk. | 926 | 0 |  |  |  | 4.003 | -0.17 | -4.2 | 2/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-SCMA__1d` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 926 | 1 | 0.0 | 0.00 | -1.049 | -1.074 | -2.11 | -2.5 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-TLKM__1d` |
| IDX:UNTR | United Tractors Tbk. | 926 | 3 | 33.3 | 1.72 | 0.248 | -0.268 | 0.76 | -1.4 | 3/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-UNTR__1d` |
| IDX:UNVR | Unilever Indonesia Tbk. | 926 | 1 | 0.0 | 0.00 | -1.041 |  | -1.02 | -1.2 | 1/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-UNVR__1d` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 926 | 1 | 0.0 | 0.00 | -1.037 | 11.037 | 1.79 | -1.0 | 2/6 | iterate | `batch.a84818544c5d.idx-52-week-high-hold__IDX-WIFI__1d` |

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
