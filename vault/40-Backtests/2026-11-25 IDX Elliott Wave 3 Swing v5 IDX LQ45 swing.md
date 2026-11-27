---
type: backtest
strategy: "[[IDX Elliott Wave 3 Swing v5]]"
symbols: [IDX LQ45]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Elliott Wave 3 Swing v5 IDX LQ45 swing

**Pooled result: works on 5 of 19 stocks with trades (45 tested); pooled OOS expectancy -0.18R over 32 trades: no edge (thin sample, the gate needs 100 trades)**

Spec `strategies/idx-elliott-wave3-swing-v5.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe LQ45, 45 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 19 / 5 |
| Positive share of stocks with trades | 26.3% |
| Median OOS expectancy (R) | -0.440 |
| Pooled OOS trades | 32 |
| Pooled OOS expectancy (R) | -0.183 |
| Pooled OOS win rate | 34.4% |
| Pooled OOS profit factor (in R) | 0.73 |
| Average trade, % of the position (net) | -1.73 |
| Average winner, % of the position (net) | 10.60 |
| Trades reaching the 10% minimum | 15.6% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 45 / 32 / -0.183 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 32 | ❌ |
| min_profit_factor | 1.30 | 0.73 | ❌ |
| max_drawdown_pct | 25 | 7.50 | ✅ |
| min_expectancy_r | 0.15 | -0.18 | ❌ |
| min_oos_to_is_ratio | 0.50 | -1.45 | ❌ |
| must_survive_2x_costs | True | -0.04 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **94,716,164** (-5.28%), max drawdown -6.5%, 31 trades taken, 1 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:EXCL | 3 | 33.3 | 1.81 | 0.889 |
| IDX:PGAS | 3 | 33.3 | 0.02 | -0.555 |
| IDX:UNTR | 4 | 25.0 | 0.11 | -0.703 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 467 | 1 | 100.0 |  | 2.515 |  | 2.38 | -0.3 | 4/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-AADI__1d` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 1173 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-ADMR__1d` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 2180 | 2 | 50.0 | 0.95 | -0.044 | -1.052 | -0.12 | -3.5 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-ADRO__1d` |
| IDX:AKRA | AKR Corporindo Tbk. | 2181 | 2 | 0.0 | 0.00 | -1.060 | -1.053 | -2.10 | -2.1 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-AKRA__1d` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-AMMN__1d` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.062 |  | -1.05 | -1.1 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-AMRT__1d` |
| IDX:ANTM | Aneka Tambang Tbk. | 2181 | 1 | 100.0 |  | 2.324 | -1.054 | 2.28 | -0.6 | 4/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-ANTM__1d` |
| IDX:ASII | Astra International Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.093 | -0.319 | -1.09 | -2.1 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-ASII__1d` |
| IDX:BBCA | Bank Central Asia Tbk. | 2181 | 2 | 50.0 | 0.82 | -0.095 | -0.144 | -0.19 | -1.5 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-BBCA__1d` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.055 | 0.054 | -1.02 | -1.2 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-BBNI__1d` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 2181 | 0 |  |  |  | 0.737 | 0.00 | 0.0 | 2/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-BBRI__1d` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 2181 | 1 | 100.0 |  | 0.371 |  | 0.37 | -1.3 | 4/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-BBTN__1d` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 2181 | 0 |  |  |  | 0.630 | 0.00 | 0.0 | 2/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-BMRI__1d` |
| IDX:BRPT | Barito Pacific Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-BRPT__1d` |
| IDX:BUMI | Bumi Resources Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-BUMI__1d` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 2180 | 0 |  |  |  | 1.961 | 0.00 | 0.0 | 2/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-CPIN__1d` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 881 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-CUAN__1d` |
| IDX:DEWA | Darma Henwa Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-DEWA__1d` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-EMTK__1d` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.052 |  | -1.05 | -1.2 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-ESSA__1d` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 2181 | 3 | 33.3 | 1.81 | 0.889 | -0.610 | 1.70 | -3.1 | 3/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-EXCL__1d` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 1106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-GOTO__1d` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 2180 | 0 |  |  |  | 0.889 | 0.00 | 0.0 | 2/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-HRTA__1d` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 2180 | 2 | 0.0 | 0.00 | -0.830 | -0.031 | -1.58 | -2.2 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-ICBP__1d` |
| IDX:INCO | Vale Indonesia Tbk. | 2180 | 0 |  |  |  | -1.075 | 0.00 | 0.0 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-INCO__1d` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 2181 | 2 | 50.0 | 0.25 | -0.402 | -0.172 | -0.75 | -2.0 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-INDF__1d` |
| IDX:INDY | Indika Energy Tbk. | 2181 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-INDY__1d` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 2180 | 1 | 100.0 |  | 2.069 |  | 2.05 | -0.4 | 4/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-INKP__1d` |
| IDX:ISAT | Indosat Tbk. | 2181 | 0 |  |  |  | 0.851 | 0.00 | 0.0 | 2/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-ISAT__1d` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 2181 | 2 | 50.0 | 0.28 | -0.440 | 0.414 | -0.81 | -2.0 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-ITMG__1d` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 2181 | 0 |  |  |  | -0.549 | 0.00 | 0.0 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-JPFA__1d` |
| IDX:KLBF | Kalbe Farma Tbk. | 2181 | 0 |  |  |  | 0.166 | 0.00 | 0.0 | 2/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-KLBF__1d` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 2180 | 0 |  |  |  | -1.054 | 0.00 | 0.0 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-MAPI__1d` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 855 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-MBMA__1d` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 2181 | 0 |  |  |  | 0.627 | 0.00 | 0.0 | 2/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-MDKA__1d` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 2181 | 0 |  |  |  | 1.986 | 0.00 | 0.0 | 2/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-MEDC__1d` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 859 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-NCKL__1d` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 2180 | 3 | 33.3 | 0.02 | -0.555 | 2.114 | -1.65 | -3.1 | 2/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-PGAS__1d` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-PGEO__1d` |
| IDX:PTBA | Bukit Asam Tbk. | 2180 | 1 | 0.0 | 0.00 | -0.254 | -0.197 | -0.25 | -1.6 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-PTBA__1d` |
| IDX:SCMA | Surya Citra Media Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.052 |  | -1.05 | -1.6 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-SCMA__1d` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 2180 | 0 |  |  |  | 0.585 | 0.00 | 0.0 | 2/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-TLKM__1d` |
| IDX:UNTR | United Tractors Tbk. | 2180 | 4 | 25.0 | 0.11 | -0.703 | 2.081 | -2.67 | -3.5 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-UNTR__1d` |
| IDX:UNVR | Unilever Indonesia Tbk. | 2181 | 0 |  |  |  | -1.070 | 0.00 | 0.0 | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-UNVR__1d` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 1421 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.ab1fd3721e1a.idx-elliott-wave-3-swing-v5__IDX-WIFI__1d` |

## Caveats

- **Survivorship bias.** LQ45 is today's list (config/universe/lq45.csv). Stocks that were delisted, or fell out of the index, are not here, so past results lean upward.
- **Per-stock gates are mostly out of reach.** `min_trades` is 100 out-of-sample trades; one stock rarely makes that many. Read the pooled numbers, and remember pooled trades share the same market days, so they are not independent.
- **Do not pick winners from the table.** The best 5 of 45 are partly luck. A strategy is not an edge until it passes the gates and a forward test.
- **Tick size (fraksi harga) is not modelled.** Fills are open ± 10 bps, not rounded to the exchange tick, and Yahoo's dividend-adjusted prices are not tick-aligned. One tick was wider than 10 bps for all 45 LQ45 stocks at the prices of 2026-11-24 (median 0.43% of price, GOTO 3.7%), so real spreads cost more than this run charges.
- **Long only**: shorts are removed because IDX retail cannot short. The rule windows run unchanged on 1d bars (they count bars, not days).
- **No auto-rejection (ARA/ARB), suspensions or liquidity limits** are modelled; a fill is assumed at any size.
- **Filter: clean.** Entries were skipped on bars where the stock failed `config/screener.yaml → backtest_filter.idx` (price, value traded, a zero-volume session, a pump or its dump), checked with only the data known then. Stocks the pump reviewer judged manipulated were not tested at all; that judgement was made today, so it carries some lookahead.
- **Last bar**: a bar still forming when the job ran is dropped.

## What we learned

- 
