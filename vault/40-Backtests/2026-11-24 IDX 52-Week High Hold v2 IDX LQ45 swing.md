---
type: backtest
strategy: "[[IDX 52-Week High Hold v2]]"
symbols: [IDX LQ45]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-24
---
# 2026-11-24 IDX 52-Week High Hold v2 IDX LQ45 swing

**Pooled result: works on 20 of 39 stocks with trades (45 tested); pooled OOS expectancy +0.07R over 118 trades: positive but below the gates (needs 0.15R and profit factor 1.3)**

Spec `strategies/idx-52w-high-hold-v2.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 60 trading days)) · universe LQ45, 45 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 39 / 20 |
| Positive share of stocks with trades | 51.3% |
| Median OOS expectancy (R) | 0.015 |
| Pooled OOS trades | 118 |
| Pooled OOS expectancy (R) | 0.071 |
| Pooled OOS win rate | 50.0% |
| Pooled OOS profit factor (in R) | 1.13 |
| Average trade, % of the position (net) | 1.43 |
| Average winner, % of the position (net) | 13.76 |
| Trades reaching the 10% minimum | 46.6% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 45 / 118 / 0.071 |

## Pooled gates (`config/risk.yaml → backtest_gates`; the drawdown, OOS/IS and 2x-cost gates belong to one equity curve, see each stock's own result)

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 118 | ✅ |
| min_profit_factor | 1.30 | 1.13 | ❌ |
| min_expectancy_r | 0.15 | 0.07 | ❌ |

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:EMTK | 3 | 100.0 |  | 1.131 |
| IDX:BRPT | 4 | 100.0 |  | 0.929 |
| IDX:DEWA | 11 | 100.0 |  | 0.809 |
| IDX:BUMI | 6 | 83.3 | 4.02 | 0.532 |
| IDX:ITMG | 3 | 33.3 | 1.29 | 0.388 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:AKRA | 5 | 0.0 | 0.00 | -1.151 |
| IDX:ESSA | 5 | 20.0 | 0.21 | -0.630 |
| IDX:UNTR | 5 | 40.0 | 0.65 | -0.307 |
| IDX:MDKA | 3 | 33.3 | 0.58 | -0.297 |
| IDX:ANTM | 3 | 33.3 | 0.63 | -0.268 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 466 | 1 | 100.0 |  | 1.519 | 1.183 | 1.44 | 0.0 | 5/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-AADI__1d` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 1172 | 1 | 100.0 |  | 0.947 | -1.038 | 0.93 | -0.1 | 3/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-ADMR__1d` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 2179 | 7 | 42.9 | 1.35 | 0.229 | 0.739 | 1.52 | -3.4 | 4/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-ADRO__1d` |
| IDX:AKRA | AKR Corporindo Tbk. | 2180 | 5 | 0.0 | 0.00 | -1.151 | -0.296 | -5.58 | -6.8 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-AKRA__1d` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 808 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-AMMN__1d` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 2180 | 2 | 50.0 | 1.75 | 0.414 | 0.146 | 0.79 | -1.0 | 5/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-AMRT__1d` |
| IDX:ANTM | Aneka Tambang Tbk. | 2180 | 3 | 33.3 | 0.63 | -0.268 | 1.123 | -0.75 | -2.1 | 2/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-ANTM__1d` |
| IDX:ASII | Astra International Tbk. | 2179 | 2 | 50.0 | 2.42 | 0.736 | 0.558 | 1.48 | -2.5 | 5/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-ASII__1d` |
| IDX:BBCA | Bank Central Asia Tbk. | 2180 | 1 | 100.0 |  | 0.778 | -0.033 | 0.70 | -1.2 | 3/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-BBCA__1d` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 2180 | 2 | 0.0 | 0.00 | -0.931 | -0.291 | -1.81 | -1.8 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-BBNI__1d` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.089 | 0.286 | -1.07 | -1.1 | 2/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-BBRI__1d` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.049 | -1.105 | -1.05 | -1.5 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-BBTN__1d` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 2180 | 2 | 0.0 | 0.00 | -1.336 | 0.499 | -2.63 | -3.5 | 2/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-BMRI__1d` |
| IDX:BRPT | Barito Pacific Tbk. | 2180 | 4 | 100.0 |  | 0.929 | 0.720 | 3.70 | -0.5 | 5/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-BRPT__1d` |
| IDX:BUMI | Bumi Resources Tbk. | 2180 | 6 | 83.3 | 4.02 | 0.532 | 0.861 | 3.22 | -1.0 | 5/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-BUMI__1d` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 2179 | 0 |  |  |  | -0.922 | 0.00 | 0.0 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-CPIN__1d` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 880 | 0 |  |  |  | -0.381 | 0.00 | 0.0 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-CUAN__1d` |
| IDX:DEWA | Darma Henwa Tbk. | 2180 | 11 | 100.0 |  | 0.809 |  | 9.25 | -0.8 | 4/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-DEWA__1d` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 2180 | 3 | 100.0 |  | 1.131 | 0.127 | 3.42 | -0.5 | 5/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-EMTK__1d` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 2179 | 5 | 20.0 | 0.21 | -0.630 | -0.122 | -3.11 | -4.4 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-ESSA__1d` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 2180 | 2 | 100.0 |  | 1.804 | 0.072 | 3.62 | -0.4 | 5/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-EXCL__1d` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 1105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-GOTO__1d` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 2179 | 10 | 70.0 | 1.98 | 0.310 | -0.116 | 3.08 | -2.3 | 4/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-HRTA__1d` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 2179 | 1 | 0.0 | 0.00 | -0.199 | -0.099 | -0.19 | -1.8 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-ICBP__1d` |
| IDX:INCO | Vale Indonesia Tbk. | 2179 | 2 | 50.0 | 1.24 | 0.114 | 0.208 | 0.23 | -1.5 | 3/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-INCO__1d` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 2180 | 2 | 50.0 | 2.45 | 0.815 | -0.773 | 1.54 | -1.5 | 3/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-INDF__1d` |
| IDX:INDY | Indika Energy Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.207 | -0.223 | -1.16 | -1.4 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-INDY__1d` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 2179 | 3 | 33.3 | 0.71 | -0.211 | 0.029 | -0.58 | -1.3 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-INKP__1d` |
| IDX:ISAT | Indosat Tbk. | 2180 | 2 | 0.0 | 0.00 | -0.903 | -0.009 | -1.78 | -2.9 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-ISAT__1d` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 2180 | 3 | 33.3 | 1.29 | 0.388 | 0.079 | 0.58 | -2.2 | 4/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-ITMG__1d` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 2180 | 4 | 50.0 | 1.28 | 0.142 | 0.735 | 0.57 | -1.8 | 2/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-JPFA__1d` |
| IDX:KLBF | Kalbe Farma Tbk. | 2180 | 0 |  |  |  | -0.450 | 0.00 | 0.0 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-KLBF__1d` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 2179 | 2 | 50.0 | 1.03 | 0.020 | -0.184 | 0.03 | -1.0 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-MAPI__1d` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 854 | 2 | 0.0 | 0.00 | -0.983 | -1.025 | -1.94 | -2.1 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-MBMA__1d` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 2180 | 3 | 33.3 | 0.58 | -0.297 | 0.726 | -0.86 | -2.7 | 2/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-MDKA__1d` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.043 | 0.023 | -1.04 | -1.4 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-MEDC__1d` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 858 | 1 | 100.0 |  | 1.100 | 1.034 | 1.08 | -1.5 | 5/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-NCKL__1d` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 2179 | 5 | 40.0 | 0.88 | -0.071 | -0.782 | -0.40 | -2.6 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-PGAS__1d` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 888 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-PGEO__1d` |
| IDX:PTBA | Bukit Asam Tbk. | 2179 | 3 | 33.3 | 1.01 | 0.015 | 0.499 | 0.03 | -2.7 | 2/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-PTBA__1d` |
| IDX:SCMA | Surya Citra Media Tbk. | 2180 | 1 | 100.0 |  | 1.036 | 0.634 | 1.04 | 0.0 | 5/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-SCMA__1d` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 2179 | 2 | 0.0 | 0.00 | -1.062 | 0.269 | -2.09 | -3.9 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-TLKM__1d` |
| IDX:UNTR | United Tractors Tbk. | 2179 | 5 | 40.0 | 0.65 | -0.307 | -0.147 | -1.27 | -2.8 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-UNTR__1d` |
| IDX:UNVR | Unilever Indonesia Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.041 | -1.074 | -1.03 | -1.2 | 1/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-UNVR__1d` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 1420 | 5 | 40.0 | 0.58 | -0.258 | 1.222 | -1.33 | -2.3 | 2/6 | iterate | `batch.1f8d762b1f07.idx-52-week-high-hold-v2__IDX-WIFI__1d` |

## Caveats

- **Survivorship bias.** LQ45 is today's list (config/universe/lq45.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 45 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
