---
type: backtest
strategy: "[[IDX 52-Week High Hold v3]]"
symbols: [IDX LQ45]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX 52-Week High Hold v3 IDX LQ45 swing

**Pooled result: works on 18 of 38 stocks with trades (45 tested); pooled OOS expectancy +0.18R over 88 trades: positive but too few trades to judge (the gate needs 100)**

Spec `strategies/idx-52w-high-hold-v3.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe LQ45, 45 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 38 / 18 |
| Positive share of stocks with trades | 47.4% |
| Median OOS expectancy (R) | -0.018 |
| Pooled OOS trades | 88 |
| Pooled OOS expectancy (R) | 0.181 |
| Pooled OOS win rate | 36.4% |
| Pooled OOS profit factor (in R) | 1.33 |
| Average trade, % of the position (net) | 2.30 |
| Average winner, % of the position (net) | 22.28 |
| Trades reaching the 10% minimum | 17.0% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 45 / 88 / 0.181 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 5 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 88 | ❌ |
| min_profit_factor | 1.30 | 1.33 | ✅ |
| max_drawdown_pct | 25 | 9.40 | ✅ |
| min_expectancy_r | 0.15 | 0.18 | ✅ |
| min_oos_to_is_ratio | 0.50 | 0.83 | ✅ |
| must_survive_2x_costs | True | 0.12 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **104,233,862** (4.23%), max drawdown -8.3%, 69 trades taken, 19 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:DEWA | 3 | 66.7 | 25.95 | 3.562 |
| IDX:PGAS | 4 | 25.0 | 2.38 | 0.598 |
| IDX:HRTA | 5 | 40.0 | 1.75 | 0.309 |
| IDX:ADRO | 7 | 28.6 | 1.10 | 0.068 |
| IDX:JPFA | 3 | 33.3 | 0.98 | -0.001 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:AKRA | 5 | 0.0 | 0.00 | -1.117 |
| IDX:ESSA | 5 | 0.0 | 0.00 | -0.890 |
| IDX:WIFI | 3 | 0.0 | 0.00 | -0.805 |
| IDX:UNTR | 5 | 40.0 | 0.29 | -0.572 |
| IDX:ITMG | 4 | 25.0 | 0.77 | -0.049 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 467 | 1 | 100.0 |  | 0.007 | 0.635 | 0.01 | -1.1 | 3/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-AADI__1d` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 1173 | 1 | 100.0 |  | 0.834 | -1.038 | 0.82 | -1.7 | 3/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-ADMR__1d` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 2180 | 7 | 28.6 | 1.10 | 0.068 | 1.308 | 0.39 | -3.2 | 2/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-ADRO__1d` |
| IDX:AKRA | AKR Corporindo Tbk. | 2181 | 5 | 0.0 | 0.00 | -1.117 | -0.229 | -5.43 | -5.6 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-AKRA__1d` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-AMMN__1d` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 2181 | 1 | 100.0 |  | 0.736 | 0.177 | 0.72 | -1.4 | 5/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-AMRT__1d` |
| IDX:ANTM | Aneka Tambang Tbk. | 2181 | 2 | 50.0 | 0.43 | -0.261 | 6.881 | -0.50 | -2.1 | 2/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-ANTM__1d` |
| IDX:ASII | Astra International Tbk. | 2180 | 2 | 100.0 |  | 1.916 | 0.254 | 3.83 | -1.6 | 5/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-ASII__1d` |
| IDX:BBCA | Bank Central Asia Tbk. | 2181 | 1 | 100.0 |  | 0.458 | -0.180 | 0.42 | -1.2 | 3/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-BBCA__1d` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 2181 | 2 | 0.0 | 0.00 | -0.931 | -0.336 | -1.81 | -1.8 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-BBNI__1d` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 2181 | 0 |  |  |  | -0.082 | 0.00 | 0.0 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-BBRI__1d` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 2181 | 1 | 0.0 | 0.00 | -0.867 | -1.080 | -0.87 | -1.3 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-BBTN__1d` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.084 | 0.784 | -1.08 | -1.2 | 2/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-BMRI__1d` |
| IDX:BRPT | Barito Pacific Tbk. | 2181 | 2 | 50.0 | 16.19 | 1.146 | 3.953 | 2.25 | -2.0 | 4/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-BRPT__1d` |
| IDX:BUMI | Bumi Resources Tbk. | 2181 | 1 | 100.0 |  | 4.923 | 3.148 | 4.91 | -3.5 | 5/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-BUMI__1d` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 2180 | 0 |  |  |  | -0.285 | 0.00 | 0.0 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-CPIN__1d` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 881 | 0 |  |  |  | -0.500 | 0.00 | 0.0 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-CUAN__1d` |
| IDX:DEWA | Darma Henwa Tbk. | 2181 | 3 | 66.7 | 25.95 | 3.562 |  | 10.85 | -1.8 | 4/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-DEWA__1d` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 2181 | 1 | 100.0 |  | 7.570 | -0.679 | 7.53 | -3.1 | 4/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-EMTK__1d` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 2180 | 5 | 0.0 | 0.00 | -0.890 | 0.464 | -4.35 | -4.5 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-ESSA__1d` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 2181 | 2 | 100.0 |  | 1.631 | 0.072 | 3.27 | -4.6 | 5/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-EXCL__1d` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 1106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-GOTO__1d` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 2180 | 5 | 40.0 | 1.75 | 0.309 | 0.013 | 1.49 | -2.9 | 5/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-HRTA__1d` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 2180 | 1 | 100.0 |  | 0.353 | -0.107 | 0.34 | -1.3 | 3/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-ICBP__1d` |
| IDX:INCO | Vale Indonesia Tbk. | 2180 | 2 | 50.0 | 2.75 | 0.732 | 1.079 | 1.42 | -2.0 | 5/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-INCO__1d` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 2181 | 2 | 50.0 | 2.07 | 0.385 | -0.730 | 0.72 | -1.8 | 3/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-INDF__1d` |
| IDX:INDY | Indika Energy Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.207 | -0.079 | -1.15 | -1.4 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-INDY__1d` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 2180 | 2 | 0.0 | 0.00 | -1.049 | -0.122 | -2.03 | -2.7 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-INKP__1d` |
| IDX:ISAT | Indosat Tbk. | 2181 | 2 | 0.0 | 0.00 | -0.767 | 0.296 | -1.51 | -2.6 | 2/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-ISAT__1d` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 2181 | 4 | 25.0 | 0.77 | -0.049 | 0.011 | -0.55 | -2.5 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-ITMG__1d` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 2181 | 3 | 33.3 | 0.98 | -0.001 | 0.806 | -0.04 | -1.8 | 2/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-JPFA__1d` |
| IDX:KLBF | Kalbe Farma Tbk. | 2181 | 0 |  |  |  | -0.395 | 0.00 | 0.0 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-KLBF__1d` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 2180 | 2 | 50.0 | 2.23 | 0.204 | -0.310 | 0.40 | -1.7 | 3/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-MAPI__1d` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 855 | 2 | 0.0 | 0.00 | -0.873 | -1.025 | -1.72 | -1.9 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-MBMA__1d` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 2181 | 2 | 50.0 | 0.52 | -0.256 | 1.280 | -0.47 | -2.6 | 2/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-MDKA__1d` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.043 | 0.710 | -1.03 | -1.4 | 2/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-MEDC__1d` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 859 | 2 | 0.0 | 0.00 | -0.794 | -0.463 | -1.58 | -2.5 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-NCKL__1d` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 2180 | 4 | 25.0 | 2.38 | 0.598 | -0.914 | 2.33 | -2.9 | 3/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-PGAS__1d` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-PGEO__1d` |
| IDX:PTBA | Bukit Asam Tbk. | 2180 | 3 | 66.7 | 0.91 | -0.034 | 1.161 | -0.10 | -1.7 | 2/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-PTBA__1d` |
| IDX:SCMA | Surya Citra Media Tbk. | 2181 | 1 | 100.0 |  | 5.082 | 2.337 | 5.08 | -3.2 | 5/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-SCMA__1d` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 2180 | 2 | 50.0 | 0.10 | -0.278 | -0.309 | -0.54 | -2.3 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-TLKM__1d` |
| IDX:UNTR | United Tractors Tbk. | 2180 | 5 | 40.0 | 0.29 | -0.572 | 0.156 | -2.53 | -3.8 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-UNTR__1d` |
| IDX:UNVR | Unilever Indonesia Tbk. | 2181 | 1 | 0.0 | 0.00 | -0.905 | -1.074 | -0.90 | -1.1 | 1/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-UNVR__1d` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 1421 | 3 | 0.0 | 0.00 | -0.805 | 4.040 | -2.36 | -3.4 | 2/6 | iterate | `batch.363d3632bfd5.idx-52-week-high-hold-v3__IDX-WIFI__1d` |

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
