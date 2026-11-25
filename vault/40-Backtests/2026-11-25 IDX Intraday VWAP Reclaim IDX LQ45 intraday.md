---
type: backtest
strategy: "[[IDX Intraday VWAP Reclaim]]"
symbols: [IDX LQ45]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday VWAP Reclaim IDX LQ45 intraday

**Pooled result: works on 4 of 45 stocks with trades (45 tested); pooled OOS expectancy -0.43R over 921 trades: no edge**

Spec `strategies/idx-intraday-vwap-reclaim.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe LQ45, 45 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 45 / 4 |
| Positive share of stocks with trades | 8.9% |
| Median OOS expectancy (R) | -0.417 |
| Pooled OOS trades | 921 |
| Pooled OOS expectancy (R) | -0.428 |
| Pooled OOS win rate | 28.9% |
| Pooled OOS profit factor (in R) | 0.52 |
| Average trade, % of the position (net) | -0.85 |
| Average winner, % of the position (net) | 3.26 |
| Trades reaching the 3% minimum | 24.4% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 44 / 904 / -0.427 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 921 | ✅ |
| min_profit_factor | 1.30 | 0.52 | ❌ |
| max_drawdown_pct | 25 | 98.20 | ❌ |
| min_expectancy_r | 0.15 | -0.43 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.62 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **56,098,992** (-43.90%), max drawdown -44.7%, 454 trades taken, 467 skipped for no room. Hit the 15.0% drawdown halt on 2026-06-10; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BUMI | 26 | 46.2 | 1.27 | 0.172 |
| IDX:ICBP | 16 | 56.2 | 1.29 | 0.157 |
| IDX:AADI | 24 | 45.8 | 1.10 | 0.065 |
| IDX:BBCA | 15 | 46.7 | 1.04 | 0.028 |
| IDX:PTBA | 20 | 40.0 | 0.99 | -0.005 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:ANTM | 27 | 11.1 | 0.16 | -0.986 |
| IDX:MDKA | 24 | 16.7 | 0.26 | -0.837 |
| IDX:MAPI | 21 | 14.3 | 0.22 | -0.807 |
| IDX:KLBF | 29 | 27.6 | 0.27 | -0.787 |
| IDX:PGEO | 27 | 22.2 | 0.24 | -0.765 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 3105 | 24 | 45.8 | 1.10 | 0.065 | -0.545 | 0.61 | -2.5 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-AADI__1h` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 3105 | 24 | 29.2 | 0.57 | -0.388 | -0.516 | -3.68 | -3.9 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-ADMR__1h` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 3106 | 15 | 33.3 | 0.28 | -0.590 | -0.497 | -3.49 | -3.9 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-ADRO__1h` |
| IDX:AKRA | AKR Corporindo Tbk. | 3104 | 25 | 28.0 | 0.51 | -0.425 | -0.270 | -4.18 | -4.5 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-AKRA__1h` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 3105 | 31 | 25.8 | 0.56 | -0.409 | -0.688 | -4.92 | -6.2 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-AMMN__1h` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 3106 | 34 | 23.5 | 0.40 | -0.567 | -0.368 | -7.44 | -8.5 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-AMRT__1h` |
| IDX:ANTM | Aneka Tambang Tbk. | 3107 | 27 | 11.1 | 0.16 | -0.986 | -0.322 | -10.04 | -10.2 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-ANTM__1h` |
| IDX:ASII | Astra International Tbk. | 3104 | 25 | 28.0 | 0.49 | -0.459 | -0.405 | -4.45 | -6.0 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-ASII__1h` |
| IDX:BBCA | Bank Central Asia Tbk. | 3107 | 15 | 46.7 | 1.04 | 0.028 | -0.299 | 0.16 | -1.9 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-BBCA__1h` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 3105 | 22 | 27.3 | 0.59 | -0.329 | -0.697 | -2.84 | -3.9 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-BBNI__1h` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 3106 | 16 | 18.8 | 0.34 | -0.626 | -0.525 | -3.94 | -4.6 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-BBRI__1h` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 3105 | 14 | 28.6 | 0.47 | -0.417 | -0.476 | -2.33 | -3.3 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-BBTN__1h` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 3106 | 9 | 44.4 | 0.66 | -0.234 | -0.513 | -0.82 | -2.7 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-BMRI__1h` |
| IDX:BRPT | Barito Pacific Tbk. | 3105 | 15 | 20.0 | 0.37 | -0.623 | 0.306 | -3.67 | -4.1 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-BRPT__1h` |
| IDX:BUMI | Bumi Resources Tbk. | 3108 | 26 | 46.2 | 1.27 | 0.172 | 0.092 | 1.76 | -1.7 | 3/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-BUMI__1h` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 3104 | 18 | 16.7 | 0.29 | -0.740 | -0.180 | -5.18 | -5.3 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-CPIN__1h` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 3105 | 29 | 34.5 | 0.74 | -0.216 | -0.426 | -2.51 | -3.2 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-CUAN__1h` |
| IDX:DEWA | Darma Henwa Tbk. | 3104 | 24 | 25.0 | 0.59 | -0.379 | 0.145 | -3.61 | -3.6 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-DEWA__1h` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 3106 | 10 | 30.0 | 0.62 | -0.324 | -0.081 | -1.32 | -2.0 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-EMTK__1h` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 3105 | 26 | 26.9 | 0.58 | -0.417 | -0.554 | -4.27 | -6.4 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-ESSA__1h` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 3105 | 15 | 20.0 | 0.35 | -0.649 | -0.836 | -3.81 | -4.7 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-EXCL__1h` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 3107 | 15 | 26.7 | 0.54 | -0.400 | -0.590 | -2.29 | -2.5 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-GOTO__1h` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 3106 | 20 | 25.0 | 0.53 | -0.473 | -0.060 | -3.72 | -4.6 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-HRTA__1h` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 3105 | 16 | 56.2 | 1.29 | 0.157 | -0.561 | 0.98 | -2.3 | 2/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-ICBP__1h` |
| IDX:INCO | Vale Indonesia Tbk. | 3102 | 24 | 20.8 | 0.41 | -0.578 | -0.123 | -5.39 | -5.4 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-INCO__1h` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 3104 | 10 | 50.0 | 0.72 | -0.150 | -0.342 | -0.60 | -1.5 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-INDF__1h` |
| IDX:INDY | Indika Energy Tbk. | 3104 | 27 | 29.6 | 0.57 | -0.380 | -0.221 | -4.05 | -4.2 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-INDY__1h` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 3105 | 22 | 31.8 | 0.66 | -0.259 | -0.174 | -2.25 | -2.4 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-INKP__1h` |
| IDX:ISAT | Indosat Tbk. | 3104 | 24 | 29.2 | 0.55 | -0.417 | -0.170 | -3.89 | -5.7 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-ISAT__1h` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 3103 | 3 | 33.3 | 0.08 | -0.764 | -0.159 | -0.84 | -1.1 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-ITMG__1h` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 3104 | 25 | 36.0 | 0.74 | -0.195 | -0.306 | -1.96 | -2.8 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-JPFA__1h` |
| IDX:KLBF | Kalbe Farma Tbk. | 3108 | 29 | 27.6 | 0.27 | -0.787 | -0.740 | -8.79 | -9.4 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-KLBF__1h` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 3103 | 21 | 14.3 | 0.22 | -0.807 | -0.222 | -6.53 | -6.5 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-MAPI__1h` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 3105 | 27 | 22.2 | 0.43 | -0.556 | -0.154 | -5.86 | -7.0 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-MBMA__1h` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 3103 | 24 | 16.7 | 0.26 | -0.837 | -0.242 | -7.69 | -7.7 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-MDKA__1h` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 3106 | 25 | 36.0 | 0.62 | -0.392 | -0.327 | -3.91 | -6.4 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-MEDC__1h` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 3105 | 22 | 27.3 | 0.50 | -0.445 | -0.018 | -3.86 | -3.9 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-NCKL__1h` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 3104 | 11 | 36.4 | 0.73 | -0.210 | -0.064 | -0.93 | -1.5 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-PGAS__1h` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 3105 | 27 | 22.2 | 0.24 | -0.765 | 0.034 | -7.95 | -8.1 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-PGEO__1h` |
| IDX:PTBA | Bukit Asam Tbk. | 3105 | 20 | 40.0 | 0.99 | -0.005 | -0.157 | -0.06 | -2.8 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-PTBA__1h` |
| IDX:SCMA | Surya Citra Media Tbk. | 3105 | 17 | 23.5 | 0.47 | -0.460 | -0.299 | -3.07 | -3.3 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-SCMA__1h` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 3105 | 18 | 27.8 | 0.48 | -0.503 | -0.414 | -3.60 | -5.1 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-TLKM__1h` |
| IDX:UNTR | United Tractors Tbk. | 3103 | 12 | 41.7 | 0.69 | -0.204 | -0.617 | -1.01 | -1.4 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-UNTR__1h` |
| IDX:UNVR | Unilever Indonesia Tbk. | 3105 | 16 | 43.8 | 0.85 | -0.110 | -0.276 | -0.73 | -3.1 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-UNVR__1h` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 3070 | 22 | 18.2 | 0.32 | -0.660 | 0.014 | -5.44 | -5.8 | 1/6 | iterate | `batch.62c426ff7c7c.idx-intraday-vwap-reclaim__IDX-WIFI__1h` |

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
