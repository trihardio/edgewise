---
type: backtest
strategy: "[[IDX Intraday Prior-Day Low Sweep]]"
symbols: [IDX LQ45]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday Prior-Day Low Sweep IDX LQ45 intraday

**Pooled result: works on 9 of 44 stocks with trades (45 tested); pooled OOS expectancy -0.50R over 332 trades: no edge**

Spec `strategies/idx-intraday-sweep-reclaim.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe LQ45, 45 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 44 / 9 |
| Positive share of stocks with trades | 20.5% |
| Median OOS expectancy (R) | -0.552 |
| Pooled OOS trades | 332 |
| Pooled OOS expectancy (R) | -0.497 |
| Pooled OOS win rate | 27.1% |
| Pooled OOS profit factor (in R) | 0.44 |
| Average trade, % of the position (net) | -0.90 |
| Average winner, % of the position (net) | 2.89 |
| Trades reaching the 3% minimum | 10.5% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 44 / 329 / -0.493 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 332 | ✅ |
| min_profit_factor | 1.30 | 0.44 | ❌ |
| max_drawdown_pct | 25 | 81.40 | ❌ |
| min_expectancy_r | 0.15 | -0.50 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.81 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **71,314,769** (-28.69%), max drawdown -28.8%, 205 trades taken, 127 skipped for no room. Hit the 15.0% drawdown halt on 2026-06-29; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:CUAN | 10 | 50.0 | 1.70 | 0.573 |
| IDX:KLBF | 4 | 50.0 | 1.32 | 0.392 |
| IDX:INDF | 7 | 57.1 | 1.15 | 0.367 |
| IDX:DEWA | 9 | 44.4 | 1.29 | 0.287 |
| IDX:INCO | 5 | 40.0 | 1.35 | 0.256 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BMRI | 8 | 0.0 | 0.00 | -1.488 |
| IDX:UNTR | 4 | 0.0 | 0.00 | -1.419 |
| IDX:CPIN | 3 | 0.0 | 0.00 | -1.390 |
| IDX:ESSA | 5 | 0.0 | 0.00 | -1.204 |
| IDX:BBTN | 6 | 0.0 | 0.00 | -1.201 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 3128 | 12 | 33.3 | 0.72 | -0.392 | -0.303 | -0.88 | -1.9 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-AADI__1h` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 3132 | 6 | 16.7 | 0.15 | -0.930 | 0.040 | -2.23 | -3.0 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-ADMR__1h` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 3132 | 10 | 20.0 | 0.54 | -0.744 | -0.724 | -1.44 | -1.8 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-ADRO__1h` |
| IDX:AKRA | AKR Corporindo Tbk. | 3128 | 11 | 27.3 | 0.37 | -0.437 | -0.427 | -1.87 | -2.0 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-AKRA__1h` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 3132 | 11 | 36.4 | 0.48 | -0.503 | -0.594 | -1.78 | -3.7 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-AMMN__1h` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 3130 | 9 | 22.2 | 0.60 | -0.476 | -0.843 | -1.15 | -1.9 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-AMRT__1h` |
| IDX:ANTM | Aneka Tambang Tbk. | 3133 | 7 | 14.3 | 0.15 | -0.816 | -0.480 | -2.05 | -2.5 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-ANTM__1h` |
| IDX:ASII | Astra International Tbk. | 3130 | 8 | 12.5 | 0.19 | -1.160 | -0.744 | -2.62 | -3.3 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-ASII__1h` |
| IDX:BBCA | Bank Central Asia Tbk. | 3136 | 10 | 20.0 | 0.26 | -0.601 | -1.371 | -2.44 | -2.7 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-BBCA__1h` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 3133 | 7 | 28.6 | 0.29 | -0.606 | -0.605 | -1.47 | -1.9 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-BBNI__1h` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 3134 | 9 | 33.3 | 0.82 | -0.006 | -0.560 | -0.32 | -1.3 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-BBRI__1h` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 3134 | 6 | 0.0 | 0.00 | -1.201 | 0.071 | -2.50 | -2.5 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-BBTN__1h` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 3133 | 8 | 0.0 | 0.00 | -1.488 | -0.573 | -2.73 | -2.9 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-BMRI__1h` |
| IDX:BRPT | Barito Pacific Tbk. | 3131 | 9 | 44.4 | 1.11 | 0.159 | 0.263 | 0.32 | -2.3 | 3/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-BRPT__1h` |
| IDX:BUMI | Bumi Resources Tbk. | 3133 | 8 | 37.5 | 0.27 | -0.486 | -0.493 | -2.70 | -3.3 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-BUMI__1h` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 3129 | 3 | 0.0 | 0.00 | -1.390 | -0.688 | -1.11 | -1.2 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-CPIN__1h` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 3131 | 10 | 50.0 | 1.70 | 0.573 | -0.426 | 2.75 | -1.8 | 3/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-CUAN__1h` |
| IDX:DEWA | Darma Henwa Tbk. | 3127 | 9 | 44.4 | 1.29 | 0.287 | 0.549 | 1.00 | -2.4 | 4/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-DEWA__1h` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 3131 | 1 | 0.0 | 0.00 | -1.096 | -0.371 | -1.09 | -1.1 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-EMTK__1h` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 3128 | 5 | 0.0 | 0.00 | -1.204 | 0.401 | -3.05 | -3.0 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-ESSA__1h` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 3130 | 4 | 0.0 | 0.00 | -0.746 | -0.096 | -1.48 | -1.8 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-EXCL__1h` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 3133 | 0 |  |  |  | -0.595 | 0.00 | 0.0 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-GOTO__1h` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 3129 | 7 | 14.3 | 0.05 | -0.999 | -0.088 | -3.08 | -3.1 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-HRTA__1h` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 3131 | 8 | 50.0 | 1.11 | 0.080 | -0.469 | 0.11 | -0.8 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-ICBP__1h` |
| IDX:INCO | Vale Indonesia Tbk. | 3131 | 5 | 40.0 | 1.35 | 0.256 | -0.247 | 0.39 | -1.3 | 3/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-INCO__1h` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 3128 | 7 | 57.1 | 1.15 | 0.367 | -0.337 | 0.20 | -1.1 | 2/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-INDF__1h` |
| IDX:INDY | Indika Energy Tbk. | 3130 | 9 | 22.2 | 0.12 | -0.873 | -0.990 | -3.72 | -3.7 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-INDY__1h` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 3131 | 12 | 16.7 | 0.12 | -0.930 | -0.335 | -3.82 | -4.2 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-INKP__1h` |
| IDX:ISAT | Indosat Tbk. | 3128 | 8 | 12.5 | 0.20 | -0.781 | -0.482 | -2.79 | -2.8 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-ISAT__1h` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 3128 | 13 | 38.5 | 0.26 | -0.620 | -1.538 | -1.93 | -2.3 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-ITMG__1h` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 3127 | 10 | 30.0 | 0.42 | -0.437 | -0.265 | -2.08 | -2.9 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-JPFA__1h` |
| IDX:KLBF | Kalbe Farma Tbk. | 3130 | 4 | 50.0 | 1.32 | 0.392 | -0.761 | 0.24 | -1.4 | 3/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-KLBF__1h` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 3128 | 7 | 28.6 | 0.38 | -0.639 | -0.765 | -1.34 | -1.9 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-MAPI__1h` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 3130 | 7 | 14.3 | 0.53 | -0.286 | -0.453 | -1.26 | -2.7 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-MBMA__1h` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 3129 | 7 | 14.3 | 0.38 | -0.774 | -0.259 | -2.10 | -2.7 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-MDKA__1h` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 3132 | 10 | 30.0 | 0.31 | -0.471 | 0.290 | -2.46 | -2.5 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-MEDC__1h` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 3130 | 8 | 37.5 | 1.17 | 0.105 | 0.008 | 0.33 | -2.0 | 2/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-NCKL__1h` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 3128 | 8 | 25.0 | 0.79 | -0.350 | -0.213 | -0.32 | -1.2 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-PGAS__1h` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 3125 | 7 | 42.9 | 0.58 | -0.276 | -0.738 | -0.76 | -1.6 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-PGEO__1h` |
| IDX:PTBA | Bukit Asam Tbk. | 3127 | 12 | 33.3 | 0.52 | -0.435 | -0.814 | -1.83 | -2.6 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-PTBA__1h` |
| IDX:SCMA | Surya Citra Media Tbk. | 3130 | 3 | 0.0 | 0.00 | -0.899 | -0.492 | -1.19 | -1.3 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-SCMA__1h` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 3130 | 5 | 20.0 | 0.08 | -1.103 | -0.528 | -1.20 | -1.5 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-TLKM__1h` |
| IDX:UNTR | United Tractors Tbk. | 3128 | 4 | 0.0 | 0.00 | -1.419 | -0.956 | -1.47 | -1.5 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-UNTR__1h` |
| IDX:UNVR | Unilever Indonesia Tbk. | 3128 | 7 | 28.6 | 0.33 | -0.423 | -0.306 | -0.79 | -1.7 | 1/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-UNVR__1h` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 3094 | 1 | 100.0 |  | 1.526 | -0.632 | 1.47 | -0.4 | 3/6 | iterate | `batch.1c2a058e3078.idx-intraday-prior-day-low-sweep__IDX-WIFI__1h` |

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
