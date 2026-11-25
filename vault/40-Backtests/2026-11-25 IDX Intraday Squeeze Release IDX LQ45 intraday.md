---
type: backtest
strategy: "[[IDX Intraday Squeeze Release]]"
symbols: [IDX LQ45]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday Squeeze Release IDX LQ45 intraday

**Pooled result: works on 17 of 44 stocks with trades (45 tested); pooled OOS expectancy -0.23R over 198 trades: no edge**

Spec `strategies/idx-intraday-squeeze-release.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe LQ45, 45 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 44 / 17 |
| Positive share of stocks with trades | 38.6% |
| Median OOS expectancy (R) | -0.170 |
| Pooled OOS trades | 198 |
| Pooled OOS expectancy (R) | -0.225 |
| Pooled OOS win rate | 37.4% |
| Pooled OOS profit factor (in R) | 0.68 |
| Average trade, % of the position (net) | -0.56 |
| Average winner, % of the position (net) | 3.48 |
| Trades reaching the 3% minimum | 19.7% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 44 / 192 / -0.241 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 198 | ✅ |
| min_profit_factor | 1.30 | 0.68 | ❌ |
| max_drawdown_pct | 25 | 40.10 | ❌ |
| min_expectancy_r | 0.15 | -0.23 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.47 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **83,215,499** (-16.78%), max drawdown -17.1%, 148 trades taken, 50 skipped for no room. Hit the 15.0% drawdown halt on 2026-10-16; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:ESSA | 6 | 50.0 | 3.61 | 0.724 |
| IDX:BBNI | 4 | 50.0 | 2.51 | 0.388 |
| IDX:UNVR | 8 | 50.0 | 1.63 | 0.309 |
| IDX:SCMA | 6 | 50.0 | 1.62 | 0.273 |
| IDX:UNTR | 3 | 66.7 | 4.12 | 0.270 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:MEDC | 5 | 20.0 | 0.28 | -1.285 |
| IDX:MAPI | 5 | 0.0 | 0.00 | -1.218 |
| IDX:ADMR | 3 | 0.0 | 0.00 | -1.202 |
| IDX:MBMA | 3 | 0.0 | 0.00 | -1.098 |
| IDX:PTBA | 5 | 20.0 | 0.02 | -0.970 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 3105 | 3 | 33.3 | 0.67 | 0.060 | 0.806 | -0.35 | -1.7 | 2/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-AADI__1h` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 3105 | 3 | 0.0 | 0.00 | -1.202 | -0.077 | -1.75 | -1.8 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-ADMR__1h` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 3106 | 6 | 33.3 | 0.81 | 0.044 | -0.927 | -0.23 | -0.8 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-ADRO__1h` |
| IDX:AKRA | AKR Corporindo Tbk. | 3104 | 6 | 33.3 | 0.46 | -0.366 | -0.072 | -0.95 | -1.2 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-AKRA__1h` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 3105 | 2 | 50.0 | 2.40 | 0.401 | -0.353 | 1.12 | -1.3 | 3/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-AMMN__1h` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 3106 | 7 | 14.3 | 0.31 | -0.664 | -0.851 | -2.66 | -4.0 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-AMRT__1h` |
| IDX:ANTM | Aneka Tambang Tbk. | 3107 | 1 | 100.0 |  | 2.621 | 0.649 | 1.07 | -0.1 | 5/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-ANTM__1h` |
| IDX:ASII | Astra International Tbk. | 3104 | 3 | 33.3 | 0.34 | -0.263 | -1.395 | -0.77 | -1.6 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-ASII__1h` |
| IDX:BBCA | Bank Central Asia Tbk. | 3107 | 5 | 60.0 | 0.98 | 0.196 | -0.243 | -0.03 | -1.3 | 2/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-BBCA__1h` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 3105 | 4 | 50.0 | 2.51 | 0.388 | -0.169 | 0.69 | -0.5 | 3/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-BBNI__1h` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 3106 | 6 | 33.3 | 0.54 | -0.201 | 0.537 | -0.69 | -1.7 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-BBRI__1h` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 3105 | 3 | 33.3 | 0.78 | -0.364 | -0.185 | -0.32 | -1.9 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-BBTN__1h` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 3106 | 4 | 75.0 | 1.90 | 0.209 | -0.500 | 0.34 | -0.6 | 3/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-BMRI__1h` |
| IDX:BRPT | Barito Pacific Tbk. | 3105 | 3 | 33.3 | 0.32 | -0.634 | -0.106 | -0.77 | -1.3 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-BRPT__1h` |
| IDX:BUMI | Bumi Resources Tbk. | 3108 | 0 |  |  |  | 0.832 | 0.00 | 0.0 | 2/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-BUMI__1h` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 3104 | 8 | 37.5 | 0.68 | -0.243 | -1.083 | -0.90 | -2.3 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-CPIN__1h` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 3105 | 6 | 33.3 | 0.70 | -0.169 | 0.022 | -1.22 | -3.9 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-CUAN__1h` |
| IDX:DEWA | Darma Henwa Tbk. | 3104 | 1 | 100.0 |  | 0.709 | 0.034 | 0.57 | -0.9 | 4/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-DEWA__1h` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 3106 | 4 | 25.0 | 0.41 | -0.490 | 0.700 | -1.50 | -2.6 | 2/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-EMTK__1h` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 3105 | 6 | 50.0 | 3.61 | 0.724 | -0.140 | 2.80 | -1.1 | 3/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-ESSA__1h` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 3105 | 2 | 100.0 |  | 1.783 | -0.096 | 1.83 | -0.3 | 3/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-EXCL__1h` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 3107 | 1 | 0.0 | 0.00 | -0.492 | -0.728 | -0.49 | -0.5 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-GOTO__1h` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 3106 | 2 | 0.0 | 0.00 | -1.159 | 0.917 | -1.41 | -2.0 | 2/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-HRTA__1h` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 3105 | 8 | 37.5 | 0.10 | -0.625 | -0.209 | -2.08 | -2.6 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-ICBP__1h` |
| IDX:INCO | Vale Indonesia Tbk. | 3102 | 3 | 33.3 | 0.51 | -0.172 | -1.249 | -0.80 | -1.3 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-INCO__1h` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 3104 | 9 | 55.6 | 0.93 | -0.082 | -0.673 | -0.14 | -1.7 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-INDF__1h` |
| IDX:INDY | Indika Energy Tbk. | 3104 | 2 | 50.0 | 1.59 | 0.349 | 0.545 | 0.45 | -0.9 | 5/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-INDY__1h` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 3105 | 4 | 25.0 | 0.42 | -0.449 | 0.118 | -1.00 | -1.2 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-INKP__1h` |
| IDX:ISAT | Indosat Tbk. | 3104 | 5 | 20.0 | 0.38 | -0.565 | -0.685 | -1.74 | -2.3 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-ISAT__1h` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 3103 | 11 | 27.3 | 0.39 | -0.608 | -1.178 | -1.84 | -1.9 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-ITMG__1h` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 3104 | 7 | 42.9 | 0.37 | -0.346 | -0.329 | -1.87 | -3.9 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-JPFA__1h` |
| IDX:KLBF | Kalbe Farma Tbk. | 3108 | 6 | 33.3 | 0.62 | -0.160 | -1.039 | -0.60 | -1.5 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-KLBF__1h` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 3103 | 5 | 0.0 | 0.00 | -1.218 | -0.855 | -2.51 | -2.6 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-MAPI__1h` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 3105 | 3 | 0.0 | 0.00 | -1.098 | 0.753 | -2.95 | -3.0 | 2/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-MBMA__1h` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 3103 | 4 | 50.0 | 1.03 | -0.027 | -0.537 | 0.04 | -1.5 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-MDKA__1h` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 3106 | 5 | 20.0 | 0.28 | -1.285 | -0.134 | -3.66 | -4.5 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-MEDC__1h` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 3105 | 2 | 50.0 | 2.11 | 0.439 | -0.266 | 0.66 | -0.9 | 3/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-NCKL__1h` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 3104 | 3 | 0.0 | 0.00 | -0.908 | -0.185 | -1.18 | -1.7 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-PGAS__1h` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 3105 | 5 | 40.0 | 0.98 | 0.009 | 0.610 | -0.04 | -1.9 | 2/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-PGEO__1h` |
| IDX:PTBA | Bukit Asam Tbk. | 3105 | 5 | 20.0 | 0.02 | -0.970 | -0.386 | -2.02 | -2.0 | 1/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-PTBA__1h` |
| IDX:SCMA | Surya Citra Media Tbk. | 3105 | 6 | 50.0 | 1.62 | 0.273 | -0.191 | 1.09 | -1.8 | 3/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-SCMA__1h` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 3105 | 5 | 60.0 | 1.42 | -0.025 | -0.659 | 0.34 | -1.2 | 2/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-TLKM__1h` |
| IDX:UNTR | United Tractors Tbk. | 3103 | 3 | 66.7 | 4.12 | 0.270 | -0.069 | 0.99 | -0.6 | 3/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-UNTR__1h` |
| IDX:UNVR | Unilever Indonesia Tbk. | 3105 | 8 | 50.0 | 1.63 | 0.309 | -0.868 | 1.07 | -1.6 | 3/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-UNVR__1h` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 3070 | 3 | 66.7 | 2.65 | 0.256 | -0.036 | 0.77 | -0.9 | 3/6 | iterate | `batch.567d970e9ed8.idx-intraday-squeeze-release__IDX-WIFI__1h` |

## Caveats

- **Survivorship bias.** LQ45 is today's list (config/universe/lq45.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 45 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1h bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
