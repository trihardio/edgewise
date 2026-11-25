---
type: backtest
strategy: "[[IDX Intraday Opening Range Break]]"
symbols: [IDX LQ45]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday Opening Range Break IDX LQ45 intraday

**Pooled result: works on 10 of 44 stocks with trades (45 tested); pooled OOS expectancy -0.22R over 416 trades: no edge**

Spec `strategies/idx-intraday-opening-range-break.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe LQ45, 45 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 44 / 10 |
| Positive share of stocks with trades | 22.7% |
| Median OOS expectancy (R) | -0.232 |
| Pooled OOS trades | 416 |
| Pooled OOS expectancy (R) | -0.223 |
| Pooled OOS win rate | 37.3% |
| Pooled OOS profit factor (in R) | 0.57 |
| Average trade, % of the position (net) | -0.91 |
| Average winner, % of the position (net) | 2.98 |
| Trades reaching the 3% minimum | 12.0% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 44 / 409 / -0.217 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 416 | ✅ |
| min_profit_factor | 1.30 | 0.57 | ❌ |
| max_drawdown_pct | 25 | 61.50 | ❌ |
| min_expectancy_r | 0.15 | -0.22 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.28 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **73,178,500** (-26.82%), max drawdown -28.3%, 256 trades taken, 160 skipped for no room. Hit the 15.0% drawdown halt on 2026-06-08; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:MEDC | 8 | 75.0 | 1.81 | 0.280 |
| IDX:TLKM | 5 | 40.0 | 1.08 | 0.207 |
| IDX:UNTR | 10 | 60.0 | 1.29 | 0.195 |
| IDX:HRTA | 10 | 60.0 | 1.14 | 0.187 |
| IDX:INDF | 8 | 62.5 | 1.11 | 0.133 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:CPIN | 6 | 0.0 | 0.00 | -1.113 |
| IDX:MAPI | 5 | 0.0 | 0.00 | -0.844 |
| IDX:BMRI | 8 | 50.0 | 0.51 | -0.736 |
| IDX:EMTK | 3 | 33.3 | 0.10 | -0.650 |
| IDX:ISAT | 12 | 16.7 | 0.09 | -0.612 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 3128 | 11 | 45.5 | 0.81 | 0.079 | 0.394 | -0.63 | -2.0 | 2/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-AADI__1h` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 3132 | 10 | 40.0 | 0.93 | 0.046 | -0.136 | -0.17 | -1.5 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-ADMR__1h` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 3132 | 11 | 45.5 | 0.36 | -0.423 | -0.196 | -1.68 | -1.7 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-ADRO__1h` |
| IDX:AKRA | AKR Corporindo Tbk. | 3128 | 14 | 50.0 | 0.63 | -0.172 | -0.644 | -1.50 | -1.8 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-AKRA__1h` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 3132 | 17 | 35.3 | 0.87 | -0.028 | -0.213 | -0.80 | -4.1 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-AMMN__1h` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 3130 | 12 | 25.0 | 0.52 | -0.142 | -0.277 | -1.70 | -3.0 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-AMRT__1h` |
| IDX:ANTM | Aneka Tambang Tbk. | 3133 | 11 | 18.2 | 0.36 | -0.538 | 0.159 | -3.34 | -3.3 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-ANTM__1h` |
| IDX:ASII | Astra International Tbk. | 3130 | 7 | 28.6 | 0.49 | -0.397 | -0.037 | -1.23 | -2.0 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-ASII__1h` |
| IDX:BBCA | Bank Central Asia Tbk. | 3136 | 6 | 33.3 | 0.44 | -0.291 | 0.077 | -1.35 | -2.5 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-BBCA__1h` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 3133 | 7 | 28.6 | 0.54 | -0.270 | -0.576 | -0.79 | -2.0 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-BBNI__1h` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 3134 | 9 | 33.3 | 1.06 | 0.021 | -0.347 | 0.13 | -1.6 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-BBRI__1h` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 3134 | 5 | 60.0 | 0.44 | -0.196 | -0.026 | -0.79 | -1.3 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-BBTN__1h` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 3133 | 8 | 50.0 | 0.51 | -0.736 | 0.070 | -1.41 | -2.7 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-BMRI__1h` |
| IDX:BRPT | Barito Pacific Tbk. | 3131 | 8 | 25.0 | 0.67 | -0.151 | 0.210 | -1.08 | -2.5 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-BRPT__1h` |
| IDX:BUMI | Bumi Resources Tbk. | 3133 | 11 | 54.5 | 1.24 | 0.068 | 0.211 | 0.85 | -2.7 | 2/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-BUMI__1h` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 3129 | 6 | 0.0 | 0.00 | -1.113 | -0.299 | -2.77 | -3.0 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-CPIN__1h` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 3131 | 8 | 37.5 | 0.30 | -0.279 | 0.416 | -2.09 | -2.7 | 2/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-CUAN__1h` |
| IDX:DEWA | Darma Henwa Tbk. | 3127 | 12 | 25.0 | 0.49 | -0.278 | 0.063 | -2.49 | -4.3 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-DEWA__1h` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 3131 | 3 | 33.3 | 0.10 | -0.650 | 0.055 | -1.94 | -1.9 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-EMTK__1h` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 3128 | 9 | 44.4 | 0.43 | -0.151 | 0.047 | -1.82 | -2.3 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-ESSA__1h` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 3130 | 11 | 27.3 | 0.20 | -0.442 | -0.072 | -3.42 | -3.4 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-EXCL__1h` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 3133 | 0 |  |  |  | -0.272 | 0.00 | 0.0 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-GOTO__1h` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 3129 | 10 | 60.0 | 1.14 | 0.187 | 0.415 | 0.34 | -1.9 | 3/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-HRTA__1h` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 3131 | 15 | 53.3 | 0.66 | -0.158 | -0.517 | -1.01 | -2.1 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-ICBP__1h` |
| IDX:INCO | Vale Indonesia Tbk. | 3131 | 11 | 27.3 | 0.37 | -0.318 | 0.363 | -3.37 | -4.5 | 2/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-INCO__1h` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 3128 | 8 | 62.5 | 1.11 | 0.133 | -0.057 | 0.14 | -0.6 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-INDF__1h` |
| IDX:INDY | Indika Energy Tbk. | 3130 | 12 | 41.7 | 0.58 | -0.193 | 0.197 | -1.95 | -2.8 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-INDY__1h` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 3131 | 9 | 22.2 | 0.40 | -0.368 | -0.104 | -1.60 | -2.2 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-INKP__1h` |
| IDX:ISAT | Indosat Tbk. | 3128 | 12 | 16.7 | 0.09 | -0.612 | -0.136 | -4.88 | -4.9 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-ISAT__1h` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 3128 | 14 | 42.9 | 0.47 | -0.286 | -0.470 | -1.24 | -1.6 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-ITMG__1h` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 3127 | 10 | 30.0 | 0.09 | -0.543 | -0.471 | -3.88 | -4.6 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-JPFA__1h` |
| IDX:KLBF | Kalbe Farma Tbk. | 3130 | 4 | 0.0 | 0.00 | -0.472 | -0.114 | -1.23 | -1.4 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-KLBF__1h` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 3128 | 5 | 0.0 | 0.00 | -0.844 | -0.150 | -2.57 | -2.7 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-MAPI__1h` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 3130 | 12 | 50.0 | 1.39 | 0.063 | -0.038 | 1.76 | -2.0 | 2/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-MBMA__1h` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 3129 | 12 | 33.3 | 0.47 | -0.277 | -0.208 | -3.03 | -4.1 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-MDKA__1h` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 3132 | 8 | 75.0 | 1.81 | 0.280 | -0.314 | 1.43 | -1.8 | 3/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-MEDC__1h` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 3130 | 7 | 57.1 | 1.25 | -0.066 | 0.034 | 0.49 | -2.1 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-NCKL__1h` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 3128 | 7 | 42.9 | 0.49 | -0.225 | -0.181 | -1.41 | -1.7 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-PGAS__1h` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 3125 | 9 | 33.3 | 0.50 | -0.348 | 0.013 | -1.74 | -2.8 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-PGEO__1h` |
| IDX:PTBA | Bukit Asam Tbk. | 3127 | 14 | 35.7 | 0.66 | -0.172 | 0.285 | -1.59 | -2.5 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-PTBA__1h` |
| IDX:SCMA | Surya Citra Media Tbk. | 3130 | 7 | 14.3 | 0.05 | -0.608 | 0.165 | -3.09 | -3.3 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-SCMA__1h` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 3130 | 5 | 40.0 | 1.08 | 0.207 | 0.050 | 0.13 | -1.2 | 3/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-TLKM__1h` |
| IDX:UNTR | United Tractors Tbk. | 3128 | 10 | 60.0 | 1.29 | 0.195 | -0.290 | 0.40 | -1.1 | 2/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-UNTR__1h` |
| IDX:UNVR | Unilever Indonesia Tbk. | 3128 | 8 | 37.5 | 0.45 | -0.236 | -0.041 | -1.14 | -1.7 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-UNVR__1h` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 3094 | 11 | 18.2 | 0.38 | -0.229 | 0.037 | -2.58 | -3.1 | 1/6 | iterate | `batch.7cd0756c4cf4.idx-intraday-opening-range-break__IDX-WIFI__1h` |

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
