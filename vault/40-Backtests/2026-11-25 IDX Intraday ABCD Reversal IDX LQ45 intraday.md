---
type: backtest
strategy: "[[IDX Intraday ABCD Reversal]]"
symbols: [IDX LQ45]
timeframe: 1h
period: 2024-12-06 → latest closed bar
engine: native batch
verdict: reject
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX Intraday ABCD Reversal IDX LQ45 intraday

**Pooled result: works on 4 of 43 stocks with trades (45 tested); pooled OOS expectancy -0.67R over 169 trades: no edge**

Spec `strategies/idx-intraday-abcd-reversal.yaml` · intraday mode (1h bars, holding capped at min(strategy's own time stop, 15 trading days); from 5 trading days it exits on the first close in profit) · universe LQ45, 45 stocks · data from 2024-12-06 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 43 / 4 |
| Positive share of stocks with trades | 9.3% |
| Median OOS expectancy (R) | -0.837 |
| Pooled OOS trades | 169 |
| Pooled OOS expectancy (R) | -0.668 |
| Pooled OOS win rate | 21.3% |
| Pooled OOS profit factor (in R) | 0.32 |
| Average trade, % of the position (net) | -1.67 |
| Average winner, % of the position (net) | 3.65 |
| Trades reaching the 3% minimum | 16.6% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 44 / 164 / -0.692 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: reject**, 1 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 169 | ✅ |
| min_profit_factor | 1.30 | 0.32 | ❌ |
| max_drawdown_pct | 25 | 69.80 | ❌ |
| min_expectancy_r | 0.15 | -0.67 | ❌ |
| min_oos_to_is_ratio | 0.50 | 0.00 | ❌ |
| must_survive_2x_costs | True | -0.69 | ❌ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **71,991,237** (-28.01%), max drawdown -29.2%, 134 trades taken, 35 skipped for no room. Hit the 15.0% drawdown halt on 2026-06-30; the rules pause trading there.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:BUMI | 3 | 100.0 |  | 1.307 |
| IDX:MEDC | 8 | 50.0 | 1.29 | 0.206 |
| IDX:SCMA | 5 | 40.0 | 1.18 | 0.111 |
| IDX:EMTK | 9 | 44.4 | 0.94 | -0.032 |
| IDX:MAPI | 4 | 25.0 | 0.72 | -0.162 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:INKP | 7 | 14.3 | 0.15 | -1.439 |
| IDX:ADMR | 7 | 14.3 | 0.15 | -1.392 |
| IDX:PGEO | 9 | 11.1 | 0.13 | -1.242 |
| IDX:ESSA | 3 | 0.0 | 0.00 | -1.197 |
| IDX:CUAN | 4 | 0.0 | 0.00 | -1.197 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 3128 | 3 | 33.3 | 0.06 | -0.753 | -0.599 | -1.09 | -1.1 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-AADI__1h` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 3132 | 7 | 14.3 | 0.15 | -1.392 | -0.343 | -4.79 | -4.8 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-ADMR__1h` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 3132 | 4 | 0.0 | 0.00 | -1.196 | 0.388 | -2.36 | -2.4 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-ADRO__1h` |
| IDX:AKRA | AKR Corporindo Tbk. | 3128 | 4 | 25.0 | 0.68 | -0.210 | 0.354 | -0.42 | -1.3 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-AKRA__1h` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 3132 | 4 | 25.0 | 0.04 | -0.864 | 0.095 | -1.69 | -2.0 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-AMMN__1h` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 3130 | 4 | 25.0 | 0.41 | -0.248 | -0.714 | -0.49 | -0.9 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-AMRT__1h` |
| IDX:ANTM | Aneka Tambang Tbk. | 3133 | 7 | 14.3 | 0.21 | -0.808 | 0.357 | -2.77 | -3.3 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-ANTM__1h` |
| IDX:ASII | Astra International Tbk. | 3130 | 1 | 0.0 | 0.00 | -1.197 | -0.227 | -0.60 | -0.6 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-ASII__1h` |
| IDX:BBCA | Bank Central Asia Tbk. | 3136 | 2 | 0.0 | 0.00 | -0.633 |  | -0.63 | -1.2 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-BBCA__1h` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 3133 | 4 | 25.0 | 0.49 | -0.449 | 0.035 | -0.90 | -1.2 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-BBNI__1h` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 3134 | 5 | 20.0 | 0.00 | -0.837 | -0.769 | -2.06 | -2.4 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-BBRI__1h` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 3134 | 4 | 25.0 | 0.13 | -1.043 | 0.006 | -2.07 | -2.7 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-BBTN__1h` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 3133 | 1 | 0.0 | 0.00 | -1.197 | -1.626 | -0.60 | -0.7 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-BMRI__1h` |
| IDX:BRPT | Barito Pacific Tbk. | 3131 | 3 | 0.0 | 0.00 | -1.197 | -1.197 | -1.78 | -1.8 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-BRPT__1h` |
| IDX:BUMI | Bumi Resources Tbk. | 3133 | 3 | 100.0 |  | 1.307 | -0.314 | 1.97 | -0.5 | 3/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-BUMI__1h` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 3129 | 2 | 0.0 | 0.00 | -1.589 | -0.946 | -1.57 | -1.6 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-CPIN__1h` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 3131 | 4 | 0.0 | 0.00 | -1.197 | -1.045 | -2.37 | -2.5 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-CUAN__1h` |
| IDX:DEWA | Darma Henwa Tbk. | 3127 | 2 | 0.0 | 0.00 | -1.195 | 0.025 | -1.20 | -1.2 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-DEWA__1h` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 3131 | 9 | 44.4 | 0.94 | -0.032 | -0.770 | -0.17 | -2.9 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-EMTK__1h` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 3128 | 3 | 0.0 | 0.00 | -1.197 | -0.380 | -1.78 | -2.0 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-ESSA__1h` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 3130 | 5 | 20.0 | 0.37 | -0.599 | 0.085 | -1.49 | -2.0 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-EXCL__1h` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 3133 | 1 | 0.0 | 0.00 | -1.197 | -0.966 | -0.60 | -0.6 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-GOTO__1h` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 3129 | 6 | 33.3 | 0.75 | -0.200 | -0.448 | -0.60 | -2.4 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-HRTA__1h` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 3131 | 2 | 0.0 | 0.00 | -0.643 | -1.065 | -0.65 | -1.3 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-ICBP__1h` |
| IDX:INCO | Vale Indonesia Tbk. | 3131 | 3 | 33.3 | 0.74 | -0.200 | 0.298 | -0.31 | -1.3 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-INCO__1h` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 3128 | 0 |  |  |  | -0.218 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-INDF__1h` |
| IDX:INDY | Indika Energy Tbk. | 3130 | 0 |  |  |  | -1.197 | 0.00 | 0.0 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-INDY__1h` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 3131 | 7 | 14.3 | 0.15 | -1.439 | 0.110 | -4.85 | -4.9 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-INKP__1h` |
| IDX:ISAT | Indosat Tbk. | 3128 | 3 | 33.3 | 0.74 | -0.199 | -0.166 | -0.31 | -0.7 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-ISAT__1h` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 3128 | 1 | 0.0 | 0.00 | -1.197 | -0.467 | -0.53 | -0.6 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-ITMG__1h` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 3127 | 7 | 0.0 | 0.00 | -1.196 | 0.173 | -4.09 | -4.4 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-JPFA__1h` |
| IDX:KLBF | Kalbe Farma Tbk. | 3130 | 4 | 0.0 | 0.00 | -1.025 | -0.289 | -2.04 | -2.5 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-KLBF__1h` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 3128 | 4 | 25.0 | 0.72 | -0.162 | 1.264 | -0.33 | -1.4 | 2/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-MAPI__1h` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 3130 | 4 | 0.0 | 0.00 | -1.196 | -0.295 | -2.37 | -2.4 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-MBMA__1h` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 3129 | 2 | 50.0 | 1.50 | 0.299 | 0.089 | 0.30 | -0.7 | 4/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-MDKA__1h` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 3132 | 8 | 50.0 | 1.29 | 0.206 | -1.073 | 0.79 | -1.7 | 2/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-MEDC__1h` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 3130 | 5 | 20.0 | 0.42 | -0.493 | -1.035 | -1.23 | -1.8 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-NCKL__1h` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 3128 | 1 | 0.0 | 0.00 | -1.197 | -0.063 | -0.60 | -0.6 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-PGAS__1h` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 3125 | 9 | 11.1 | 0.13 | -1.242 | -0.156 | -5.46 | -6.2 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-PGEO__1h` |
| IDX:PTBA | Bukit Asam Tbk. | 3127 | 5 | 20.0 | 0.37 | -0.594 | -1.197 | -1.48 | -2.7 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-PTBA__1h` |
| IDX:SCMA | Surya Citra Media Tbk. | 3130 | 5 | 40.0 | 1.18 | 0.111 | 0.155 | 0.27 | -1.8 | 2/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-SCMA__1h` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 3130 | 1 | 0.0 | 0.00 | -1.196 | -0.133 | -0.60 | -1.1 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-TLKM__1h` |
| IDX:UNTR | United Tractors Tbk. | 3128 | 2 | 0.0 | 0.00 | -1.197 |  | -1.12 | -1.5 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-UNTR__1h` |
| IDX:UNVR | Unilever Indonesia Tbk. | 3128 | 3 | 33.3 | 0.74 | -0.200 | -0.450 | -0.31 | -1.8 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-UNVR__1h` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 3094 | 5 | 40.0 | 0.65 | -0.243 | 0.114 | -0.61 | -1.8 | 1/6 | iterate | `batch.99b2a8f51ec3.idx-intraday-abcd-reversal__IDX-WIFI__1h` |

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
