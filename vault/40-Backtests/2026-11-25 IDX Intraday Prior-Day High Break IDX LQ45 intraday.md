---
type: backtest
strategy: "[[IDX Intraday Prior-Day High Break]]"
symbols: [IDX LQ45]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday Prior-Day High Break IDX LQ45 intraday

**Pooled result: works on 12 of 44 stocks with trades (45 tested); pooled OOS expectancy -0.32R over 231 trades: no edge**

Spec `strategies/idx-intraday-prior-day-high-break.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe LQ45, 45 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 44 / 12 |
| Positive share of stocks with trades | 27.3% |
| Median OOS expectancy (R) | -0.454 |
| Pooled OOS trades | 231 |
| Pooled OOS expectancy (R) | -0.319 |
| Pooled OOS win rate | 32.9% |
| Pooled OOS profit factor (in R) | 0.57 |
| Average trade, % of the position (net) | -0.94 |
| Average winner, % of the position (net) | 3.85 |
| Trades reaching the 3% minimum | 25.5% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 44 / 228 / -0.315 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 231 | ✅ |
| min_profit_factor | 1.30 | 0.57 | ❌ |
| max_drawdown_pct | 25 | 53.20 | ❌ |
| min_expectancy_r | 0.15 | -0.32 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.54 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **79,907,901** (-20.09%), max drawdown -21.7%, 146 trades taken, 85 skipped for no room. Hit the 15.0% drawdown halt on 2026-10-16; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BMRI | 3 | 100.0 |  | 1.237 |
| IDX:AADI | 7 | 85.7 | 4.82 | 1.006 |
| IDX:ADRO | 5 | 60.0 | 3.02 | 0.568 |
| IDX:AMRT | 5 | 80.0 | 6.35 | 0.486 |
| IDX:ICBP | 8 | 37.5 | 1.24 | 0.387 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BRPT | 6 | 0.0 | 0.00 | -1.453 |
| IDX:DEWA | 3 | 0.0 | 0.00 | -1.144 |
| IDX:INDY | 4 | 0.0 | 0.00 | -1.128 |
| IDX:MBMA | 6 | 0.0 | 0.00 | -1.038 |
| IDX:INCO | 5 | 0.0 | 0.00 | -0.987 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 3128 | 7 | 85.7 | 4.82 | 1.006 | -0.799 | 3.53 | -1.6 | 3/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-AADI__1h` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 3132 | 8 | 25.0 | 0.63 | -0.384 | -0.547 | -1.02 | -1.8 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-ADMR__1h` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 3132 | 5 | 60.0 | 3.02 | 0.568 | -0.217 | 1.57 | -0.8 | 3/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-ADRO__1h` |
| IDX:AKRA | AKR Corporindo Tbk. | 3128 | 5 | 20.0 | 0.35 | -0.757 | -0.397 | -1.65 | -2.5 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-AKRA__1h` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 3132 | 6 | 50.0 | 1.81 | 0.014 | -0.964 | 1.20 | -1.6 | 2/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-AMMN__1h` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 3130 | 5 | 80.0 | 6.35 | 0.486 | -0.262 | 1.77 | -1.0 | 3/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-AMRT__1h` |
| IDX:ANTM | Aneka Tambang Tbk. | 3133 | 3 | 0.0 | 0.00 | -0.945 | 0.557 | -2.11 | -2.1 | 2/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-ANTM__1h` |
| IDX:ASII | Astra International Tbk. | 3130 | 6 | 66.7 | 1.86 | 0.244 | -0.266 | 0.98 | -1.2 | 3/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-ASII__1h` |
| IDX:BBCA | Bank Central Asia Tbk. | 3136 | 6 | 33.3 | 0.49 | -0.488 | -0.975 | -1.10 | -1.5 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-BBCA__1h` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 3133 | 5 | 40.0 | 0.59 | -0.453 | -1.121 | -0.69 | -1.8 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-BBNI__1h` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 3134 | 6 | 0.0 | 0.00 | -0.758 | -0.395 | -1.59 | -1.7 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-BBRI__1h` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 3134 | 3 | 33.3 | 0.56 | -0.450 | -0.352 | -0.70 | -1.7 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-BBTN__1h` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 3133 | 3 | 100.0 |  | 1.237 | -0.250 | 1.87 | -0.6 | 3/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-BMRI__1h` |
| IDX:BRPT | Barito Pacific Tbk. | 3131 | 6 | 0.0 | 0.00 | -1.453 | 0.075 | -6.26 | -6.6 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-BRPT__1h` |
| IDX:BUMI | Bumi Resources Tbk. | 3133 | 5 | 40.0 | 0.71 | -0.114 | -0.016 | -0.72 | -2.1 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-BUMI__1h` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 3129 | 8 | 37.5 | 1.06 | 0.225 | -0.322 | 0.15 | -1.6 | 2/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-CPIN__1h` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 3131 | 6 | 50.0 | 0.84 | -0.036 | 0.283 | -0.42 | -1.8 | 2/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-CUAN__1h` |
| IDX:DEWA | Darma Henwa Tbk. | 3127 | 3 | 0.0 | 0.00 | -1.144 | -0.489 | -2.42 | -2.7 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-DEWA__1h` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 3131 | 5 | 20.0 | 0.32 | -0.455 | 0.210 | -2.13 | -2.5 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-EMTK__1h` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 3128 | 3 | 33.3 | 0.54 | -0.450 | 0.022 | -0.76 | -1.9 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-ESSA__1h` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 3130 | 4 | 50.0 | 1.83 | 0.248 | -0.354 | 0.81 | -1.1 | 3/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-EXCL__1h` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 3133 | 0 |  |  |  | 0.074 | 0.00 | 0.0 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-GOTO__1h` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 3129 | 4 | 25.0 | 0.36 | -0.548 | 0.208 | -1.40 | -1.5 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-HRTA__1h` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 3131 | 8 | 37.5 | 1.24 | 0.387 | -0.723 | 0.51 | -2.3 | 2/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-ICBP__1h` |
| IDX:INCO | Vale Indonesia Tbk. | 3131 | 5 | 0.0 | 0.00 | -0.987 | -0.516 | -3.10 | -3.3 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-INCO__1h` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 3128 | 6 | 33.3 | 0.62 | -0.408 | -0.311 | -0.84 | -1.5 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-INDF__1h` |
| IDX:INDY | Indika Energy Tbk. | 3130 | 4 | 0.0 | 0.00 | -1.128 | -0.029 | -3.44 | -3.4 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-INDY__1h` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 3131 | 2 | 0.0 | 0.00 | -1.025 | -0.660 | -0.93 | -1.2 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-INKP__1h` |
| IDX:ISAT | Indosat Tbk. | 3128 | 3 | 33.3 | 0.59 | -0.637 | 0.184 | -0.78 | -1.9 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-ISAT__1h` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 3128 | 5 | 60.0 | 2.12 | 0.341 | -0.401 | 0.79 | -0.6 | 3/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-ITMG__1h` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 3127 | 4 | 50.0 | 1.07 | 0.093 | -0.191 | 0.08 | -1.3 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-JPFA__1h` |
| IDX:KLBF | Kalbe Farma Tbk. | 3130 | 6 | 66.7 | 0.82 | -0.323 | -0.655 | -0.69 | -3.4 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-KLBF__1h` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 3128 | 6 | 0.0 | 0.00 | -0.869 | 0.024 | -2.53 | -2.6 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-MAPI__1h` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 3130 | 6 | 0.0 | 0.00 | -1.038 | -0.516 | -4.94 | -4.9 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-MBMA__1h` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 3129 | 5 | 20.0 | 0.35 | -0.783 | -0.206 | -1.64 | -2.5 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-MDKA__1h` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 3132 | 9 | 55.6 | 1.61 | 0.136 | -0.677 | 1.41 | -2.3 | 2/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-MEDC__1h` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 3130 | 5 | 20.0 | 0.25 | -0.772 | -0.226 | -2.53 | -3.1 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-NCKL__1h` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 3128 | 6 | 16.7 | 0.47 | -0.641 | 0.560 | -1.00 | -1.8 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-PGAS__1h` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 3125 | 4 | 25.0 | 0.43 | -0.112 | 0.010 | -1.16 | -1.8 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-PGEO__1h` |
| IDX:PTBA | Bukit Asam Tbk. | 3127 | 7 | 28.6 | 1.02 | -0.050 | -0.380 | 0.04 | -1.4 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-PTBA__1h` |
| IDX:SCMA | Surya Citra Media Tbk. | 3130 | 3 | 0.0 | 0.00 | -0.601 | 0.155 | -1.37 | -1.7 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-SCMA__1h` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 3130 | 5 | 20.0 | 0.49 | -0.547 | -0.351 | -0.90 | -1.5 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-TLKM__1h` |
| IDX:UNTR | United Tractors Tbk. | 3128 | 7 | 42.9 | 0.48 | -0.746 | -1.236 | -1.76 | -2.3 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-UNTR__1h` |
| IDX:UNVR | Unilever Indonesia Tbk. | 3128 | 9 | 11.1 | 0.26 | -0.743 | -0.344 | -2.58 | -3.1 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-UNVR__1h` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 3094 | 4 | 25.0 | 0.22 | -0.696 | -0.257 | -1.86 | -1.9 | 1/6 | iterate | `batch.fc30cb770bff.idx-intraday-prior-day-high-break__IDX-WIFI__1h` |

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
