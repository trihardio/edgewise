---
type: backtest
strategy: "[[IDX Intraday Gap-Down Reversal]]"
symbols: [IDX LQ45]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday Gap-Down Reversal IDX LQ45 intraday

**Pooled result: works on 7 of 16 stocks with trades (45 tested); pooled OOS expectancy -0.12R over 20 trades: no edge (thin sample, the gate needs 100 trades)**

Spec `strategies/idx-intraday-gap-down-reversal.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe LQ45, 45 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 16 / 7 |
| Positive share of stocks with trades | 43.8% |
| Median OOS expectancy (R) | -0.223 |
| Pooled OOS trades | 20 |
| Pooled OOS expectancy (R) | -0.124 |
| Pooled OOS win rate | 40.0% |
| Pooled OOS profit factor (in R) | 0.75 |
| Average trade, % of the position (net) | -0.75 |
| Average winner, % of the position (net) | 3.01 |
| Trades reaching the 3% minimum | 15.0% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 44 / 20 / -0.124 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 20 | ❌ |
| min_profit_factor | 1.30 | 0.75 | ❌ |
| max_drawdown_pct | 25 | 5.70 | ✅ |
| min_expectancy_r | 0.15 | -0.12 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.24 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **98,339,813** (-1.66%), max drawdown -3.7%, 19 trades taken, 1 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 3105 | 0 |  |  |  | -0.368 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-AADI__1h` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 3105 | 1 | 100.0 |  | 1.598 | -0.398 | 0.40 | 0.0 | 3/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-ADMR__1h` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 3106 | 0 |  |  |  | -1.112 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-ADRO__1h` |
| IDX:AKRA | AKR Corporindo Tbk. | 3104 | 1 | 0.0 | 0.00 | -1.166 | 0.915 | -0.69 | -0.8 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-AKRA__1h` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 3105 | 1 | 100.0 |  | 1.004 | 1.531 | 0.79 | -0.4 | 5/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-AMMN__1h` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 3106 | 1 | 0.0 | 0.00 | -0.504 | -0.725 | -0.50 | -0.6 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-AMRT__1h` |
| IDX:ANTM | Aneka Tambang Tbk. | 3107 | 2 | 0.0 | 0.00 | -1.238 | -0.620 | -1.02 | -1.1 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-ANTM__1h` |
| IDX:ASII | Astra International Tbk. | 3104 | 0 |  |  |  | -0.573 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-ASII__1h` |
| IDX:BBCA | Bank Central Asia Tbk. | 3107 | 1 | 100.0 |  | 0.087 |  | 0.04 | -0.2 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-BBCA__1h` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 3105 | 0 |  |  |  | -1.575 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-BBNI__1h` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 3106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-BBRI__1h` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 3105 | 0 |  |  |  | 1.763 | 0.00 | 0.0 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-BBTN__1h` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 3106 | 0 |  |  |  | 0.131 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-BMRI__1h` |
| IDX:BRPT | Barito Pacific Tbk. | 3105 | 1 | 0.0 | 0.00 | -0.754 | 1.456 | -0.75 | -0.9 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-BRPT__1h` |
| IDX:BUMI | Bumi Resources Tbk. | 3108 | 1 | 100.0 |  | 0.239 | 0.202 | 0.20 | -0.5 | 5/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-BUMI__1h` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 3104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-CPIN__1h` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 3105 | 2 | 50.0 | 2.38 | 0.354 | 0.222 | 0.93 | -0.8 | 5/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-CUAN__1h` |
| IDX:DEWA | Darma Henwa Tbk. | 3104 | 0 |  |  |  | 0.770 | 0.00 | 0.0 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-DEWA__1h` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 3106 | 0 |  |  |  | -0.485 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-EMTK__1h` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 3105 | 0 |  |  |  | 0.737 | 0.00 | 0.0 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-ESSA__1h` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 3105 | 0 |  |  |  | -0.518 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-EXCL__1h` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 3107 | 0 |  |  |  | -1.216 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-GOTO__1h` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 3106 | 1 | 100.0 |  | 1.235 | 0.532 | 0.85 | -0.4 | 5/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-HRTA__1h` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 3105 | 0 |  |  |  | 0.711 | 0.00 | 0.0 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-ICBP__1h` |
| IDX:INCO | Vale Indonesia Tbk. | 3102 | 1 | 0.0 | 0.00 | -0.371 | 1.687 | -0.24 | -0.6 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-INCO__1h` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 3104 | 0 |  |  |  | -1.527 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-INDF__1h` |
| IDX:INDY | Indika Energy Tbk. | 3104 | 2 | 50.0 | 0.96 | -0.074 | 0.932 | -0.01 | -0.8 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-INDY__1h` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 3105 | 1 | 0.0 | 0.00 | -0.735 | 0.828 | -0.57 | -0.6 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-INKP__1h` |
| IDX:ISAT | Indosat Tbk. | 3104 | 0 |  |  |  | 0.259 | 0.00 | 0.0 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-ISAT__1h` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 3103 | 0 |  |  |  | -1.265 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-ITMG__1h` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 3104 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-JPFA__1h` |
| IDX:KLBF | Kalbe Farma Tbk. | 3108 | 1 | 0.0 | 0.00 | -1.282 | -1.300 | -0.45 | -0.7 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-KLBF__1h` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 3103 | 0 |  |  |  | -1.160 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-MAPI__1h` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 3105 | 0 |  |  |  | -0.779 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-MBMA__1h` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 3103 | 2 | 0.0 | 0.00 | -0.498 | 0.882 | -0.95 | -1.5 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-MDKA__1h` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 3106 | 0 |  |  |  | -0.144 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-MEDC__1h` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 3105 | 0 |  |  |  | 0.874 | 0.00 | 0.0 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-NCKL__1h` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 3104 | 0 |  |  |  | -0.146 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-PGAS__1h` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 3105 | 1 | 100.0 |  | 1.086 | -0.001 | 0.59 | -0.3 | 4/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-PGEO__1h` |
| IDX:PTBA | Bukit Asam Tbk. | 3105 | 0 |  |  |  | 1.670 | 0.00 | 0.0 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-PTBA__1h` |
| IDX:SCMA | Surya Citra Media Tbk. | 3105 | 0 |  |  |  | -1.060 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-SCMA__1h` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 3105 | 0 |  |  |  | -0.658 | 0.00 | 0.0 | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-TLKM__1h` |
| IDX:UNTR | United Tractors Tbk. | 3103 | 0 |  |  |  | 0.943 | 0.00 | 0.0 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-UNTR__1h` |
| IDX:UNVR | Unilever Indonesia Tbk. | 3105 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-UNVR__1h` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 3070 | 0 |  |  |  | 0.167 | 0.00 | 0.0 | 2/6 | iterate | `batch.77fe25e769b2.idx-intraday-gap-down-reversal__IDX-WIFI__1h` |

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
