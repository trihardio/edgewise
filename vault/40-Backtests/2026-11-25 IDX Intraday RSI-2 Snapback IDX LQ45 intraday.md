---
type: backtest
strategy: "[[IDX Intraday RSI-2 Snapback]]"
symbols: [IDX LQ45]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday RSI-2 Snapback IDX LQ45 intraday

**Pooled result: works on 2 of 45 stocks with trades (45 tested); pooled OOS expectancy -0.23R over 549 trades: no edge**

Spec `strategies/idx-intraday-rsi2-snapback.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe LQ45, 45 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 45 / 2 |
| Positive share of stocks with trades | 4.4% |
| Median OOS expectancy (R) | -0.204 |
| Pooled OOS trades | 549 |
| Pooled OOS expectancy (R) | -0.233 |
| Pooled OOS win rate | 36.1% |
| Pooled OOS profit factor (in R) | 0.28 |
| Average trade, % of the position (net) | -0.72 |
| Average winner, % of the position (net) | 0.85 |
| Trades reaching the 3% minimum | 1.5% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 44 / 545 / -0.234 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 549 | ✅ |
| min_profit_factor | 1.30 | 0.28 | ❌ |
| max_drawdown_pct | 25 | 72.50 | ❌ |
| min_expectancy_r | 0.15 | -0.23 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.37 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **73,579,489** (-26.42%), max drawdown -26.4%, 338 trades taken, 211 skipped for no room. Hit the 15.0% drawdown halt on 2026-08-27; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:KLBF | 17 | 64.7 | 1.39 | 0.026 |
| IDX:BBRI | 14 | 42.9 | 1.06 | 0.018 |
| IDX:PTBA | 12 | 58.3 | 0.75 | -0.037 |
| IDX:ADRO | 14 | 57.1 | 0.66 | -0.065 |
| IDX:BBTN | 9 | 33.3 | 0.57 | -0.088 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:EMTK | 3 | 33.3 | 0.03 | -0.594 |
| IDX:UNTR | 13 | 15.4 | 0.16 | -0.577 |
| IDX:TLKM | 12 | 16.7 | 0.03 | -0.563 |
| IDX:BMRI | 12 | 8.3 | 0.19 | -0.439 |
| IDX:MDKA | 12 | 33.3 | 0.17 | -0.418 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 3128 | 12 | 33.3 | 0.21 | -0.323 | -0.123 | -1.98 | -2.5 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-AADI__1h` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 3132 | 9 | 44.4 | 0.29 | -0.176 | -0.154 | -0.83 | -1.0 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-ADMR__1h` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 3132 | 14 | 57.1 | 0.66 | -0.065 | -0.093 | -0.43 | -0.7 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-ADRO__1h` |
| IDX:AKRA | AKR Corporindo Tbk. | 3128 | 16 | 25.0 | 0.20 | -0.271 | -0.303 | -1.97 | -2.2 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-AKRA__1h` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 3132 | 16 | 43.8 | 0.58 | -0.105 | -0.145 | -1.47 | -1.9 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-AMMN__1h` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 3130 | 9 | 33.3 | 0.63 | -0.096 | -0.265 | -0.36 | -1.0 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-AMRT__1h` |
| IDX:ANTM | Aneka Tambang Tbk. | 3133 | 15 | 40.0 | 0.26 | -0.253 | -0.090 | -2.16 | -2.2 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-ANTM__1h` |
| IDX:ASII | Astra International Tbk. | 3130 | 14 | 57.1 | 0.53 | -0.132 | -0.176 | -1.06 | -1.7 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-ASII__1h` |
| IDX:BBCA | Bank Central Asia Tbk. | 3136 | 17 | 35.3 | 0.35 | -0.190 | -0.407 | -1.60 | -2.5 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-BBCA__1h` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 3133 | 19 | 10.5 | 0.09 | -0.257 | -0.402 | -1.98 | -2.1 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-BBNI__1h` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 3134 | 14 | 42.9 | 1.06 | 0.018 | -0.486 | 0.06 | -1.0 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-BBRI__1h` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 3134 | 9 | 33.3 | 0.57 | -0.088 | -0.148 | -0.38 | -0.7 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-BBTN__1h` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 3106 | 12 | 8.3 | 0.19 | -0.439 | -0.269 | -2.60 | -3.1 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-BMRI__1h` |
| IDX:BRPT | Barito Pacific Tbk. | 3105 | 9 | 33.3 | 0.25 | -0.355 | -0.101 | -1.92 | -2.1 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-BRPT__1h` |
| IDX:BUMI | Bumi Resources Tbk. | 3108 | 15 | 46.7 | 0.15 | -0.326 | -0.033 | -4.35 | -4.8 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-BUMI__1h` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 3104 | 2 | 0.0 | 0.00 | -0.078 | -0.246 | -0.11 | -0.3 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-CPIN__1h` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 3105 | 13 | 38.5 | 0.39 | -0.189 | -0.109 | -2.28 | -2.9 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-CUAN__1h` |
| IDX:DEWA | Darma Henwa Tbk. | 3104 | 8 | 62.5 | 0.60 | -0.090 | -0.060 | -0.51 | -0.9 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-DEWA__1h` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 3106 | 3 | 33.3 | 0.03 | -0.594 | -0.130 | -1.78 | -1.8 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-EMTK__1h` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 3105 | 12 | 33.3 | 0.28 | -0.203 | -0.273 | -2.05 | -2.7 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-ESSA__1h` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 3105 | 10 | 20.0 | 0.31 | -0.204 | 0.032 | -1.27 | -1.5 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-EXCL__1h` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 3107 | 2 | 0.0 | 0.00 | -0.061 | -0.258 | -0.12 | -0.1 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-GOTO__1h` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 3106 | 13 | 30.8 | 0.22 | -0.302 | -0.188 | -2.94 | -3.2 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-HRTA__1h` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 3105 | 13 | 15.4 | 0.13 | -0.392 | -0.243 | -2.23 | -2.7 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-ICBP__1h` |
| IDX:INCO | Vale Indonesia Tbk. | 3102 | 12 | 33.3 | 0.23 | -0.284 | -0.123 | -2.53 | -2.7 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-INCO__1h` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 3104 | 14 | 35.7 | 0.08 | -0.265 | -0.215 | -1.50 | -1.6 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-INDF__1h` |
| IDX:INDY | Indika Energy Tbk. | 3104 | 20 | 55.0 | 0.48 | -0.185 | -0.136 | -3.05 | -3.2 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-INDY__1h` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 3105 | 10 | 70.0 | 0.62 | -0.105 | -0.321 | -0.45 | -1.2 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-INKP__1h` |
| IDX:ISAT | Indosat Tbk. | 3104 | 12 | 33.3 | 0.27 | -0.212 | 0.069 | -2.23 | -2.8 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-ISAT__1h` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 3103 | 11 | 18.2 | 0.05 | -0.359 | -0.473 | -1.14 | -1.2 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-ITMG__1h` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 3104 | 10 | 50.0 | 0.40 | -0.159 | -0.024 | -1.00 | -1.3 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-JPFA__1h` |
| IDX:KLBF | Kalbe Farma Tbk. | 3108 | 17 | 64.7 | 1.39 | 0.026 | -0.125 | 0.38 | -0.7 | 2/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-KLBF__1h` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 3103 | 17 | 47.1 | 0.67 | -0.142 | -0.202 | -0.42 | -1.3 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-MAPI__1h` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 3105 | 14 | 42.9 | 0.22 | -0.247 | -0.120 | -3.22 | -3.3 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-MBMA__1h` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 3103 | 12 | 33.3 | 0.17 | -0.418 | -0.073 | -4.19 | -4.2 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-MDKA__1h` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 3106 | 12 | 41.7 | 0.43 | -0.107 | -0.070 | -1.29 | -2.0 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-MEDC__1h` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 3105 | 12 | 41.7 | 0.45 | -0.096 | -0.104 | -1.07 | -1.3 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-NCKL__1h` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 3104 | 15 | 20.0 | 0.12 | -0.371 | -0.143 | -2.21 | -2.4 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-PGAS__1h` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 3105 | 10 | 30.0 | 0.17 | -0.328 | -0.106 | -2.06 | -2.2 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-PGEO__1h` |
| IDX:PTBA | Bukit Asam Tbk. | 3105 | 12 | 58.3 | 0.75 | -0.037 | -0.179 | -0.37 | -1.4 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-PTBA__1h` |
| IDX:SCMA | Surya Citra Media Tbk. | 3105 | 4 | 0.0 | 0.00 | -0.132 | -0.121 | -0.47 | -0.8 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-SCMA__1h` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 3105 | 12 | 16.7 | 0.03 | -0.563 | -0.257 | -3.60 | -3.7 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-TLKM__1h` |
| IDX:UNTR | United Tractors Tbk. | 3103 | 13 | 15.4 | 0.16 | -0.577 | -0.231 | -2.62 | -2.6 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-UNTR__1h` |
| IDX:UNVR | Unilever Indonesia Tbk. | 3105 | 17 | 17.6 | 0.09 | -0.333 | -0.006 | -2.48 | -2.6 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-UNVR__1h` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 3070 | 17 | 35.3 | 0.23 | -0.350 | -0.132 | -4.33 | -4.3 | 1/6 | iterate | `batch.89d0fb154d8a.idx-intraday-rsi-2-snapback__IDX-WIFI__1h` |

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
