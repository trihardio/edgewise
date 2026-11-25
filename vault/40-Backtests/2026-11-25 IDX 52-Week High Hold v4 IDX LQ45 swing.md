---
type: backtest
strategy: "[[IDX 52-Week High Hold v4]]"
symbols: [IDX LQ45]
timeframe: 1d
period: 2018-01-01 → latest closed bar
engine: native batch
verdict: iterate
tags: [backtest, idx, batch]
source: edgewise
updated: 2026-11-25
---
# 2026-11-25 IDX 52-Week High Hold v4 IDX LQ45 swing

**Pooled result: works on 16 of 34 stocks with trades (45 tested); pooled OOS expectancy +0.24R over 66 trades: positive but too few trades to judge (the gate needs 100)**

Spec `strategies/idx-52w-high-hold-v4.yaml` · swing mode (1d bars, holding capped at min(strategy's own time stop, 126 trading days); from 105 trading days it exits on the first close in profit) · universe LQ45, 45 stocks · data from 2018-01-01 (Yahoo, dividend-adjusted) · costs: buy 0.15% / sell 0.25% / slippage 10.0 bps · lot 100 · long only · account IDR 100,000,000 · out-of-sample = last 30% of each stock's bars.

## Summary

| Measure | Value |
|---|---|
| Stocks tested / with OOS trades / positive OOS expectancy | 45 / 34 / 16 |
| Positive share of stocks with trades | 47.1% |
| Median OOS expectancy (R) | -0.296 |
| Pooled OOS trades | 66 |
| Pooled OOS expectancy (R) | 0.237 |
| Pooled OOS win rate | 34.8% |
| Pooled OOS profit factor (in R) | 1.42 |
| Average trade, % of the position (net) | 2.99 |
| Average winner, % of the position (net) | 25.19 |
| Trades reaching the 10% minimum | 16.7% |
| Liquid stocks only (≥ 5 bn a day): stocks / trades / expectancy (R) | 45 / 66 / 0.237 |

## Gates on the pooled out-of-sample trades (`config/risk.yaml → backtest_gates`, the single-backtest gates; drawdown is the pooled path at the spec's risk per trade, 2x costs each stock's own run)

**Verdict: iterate**, 5 of 6 gates passed.

| Gate | Threshold | Value | Pass |
|---|---|---|---|
| min_trades | 100 | 66 | ❌ |
| min_profit_factor | 1.30 | 1.42 | ✅ |
| max_drawdown_pct | 25 | 8.00 | ✅ |
| min_expectancy_r | 0.15 | 0.24 | ✅ |
| min_oos_to_is_ratio | 0.50 | 1.65 | ✅ |
| must_survive_2x_costs | True | 0.07 | ✅ |

## Demo account (one account, `config/risk.yaml` sizing, out-of-sample trades in time order)

IDR 100,000,000 → **110,067,202** (10.07%), max drawdown -7.0%, 54 trades taken, 12 skipped for no room.

## Best 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:DEWA | 3 | 66.7 | 25.95 | 3.562 |
| IDX:PGAS | 3 | 33.3 | 2.67 | 0.865 |
| IDX:ITMG | 3 | 33.3 | 1.37 | 0.301 |
| IDX:UNTR | 3 | 66.7 | 1.05 | 0.019 |
| IDX:ADRO | 6 | 16.7 | 0.99 | 0.003 |

## Worst 5 by OOS expectancy (stocks with at least 3 OOS trades)

| Symbol | Trades | Win % | PF | Expectancy (R) |
|---|---|---|---|---|
| IDX:AKRA | 3 | 0.0 | 0.00 | -1.382 |
| IDX:ESSA | 5 | 0.0 | 0.00 | -0.890 |
| IDX:WIFI | 3 | 0.0 | 0.00 | -0.805 |
| IDX:HRTA | 4 | 25.0 | 0.29 | -0.348 |

## Per stock (out-of-sample unless marked IS)

| Symbol | Name | Bars | Trades | Win % | PF | Exp R | Exp R IS | Return % | Max DD % | Gates | Verdict | Result id |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IDX:AADI | Adaro Andalan Indonesia Tbk. | 467 | 1 | 100.0 |  | 0.007 | 0.635 | 0.01 | -1.1 | 3/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-AADI__1d` |
| IDX:ADMR | Alamtri Minerals Indonesia Tbk. | 1173 | 0 |  |  |  | -1.038 | 0.00 | 0.0 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-ADMR__1d` |
| IDX:ADRO | Alamtri Resources Indonesia Tbk. | 2180 | 6 | 16.7 | 0.99 | 0.003 | 1.308 | -0.06 | -3.5 | 2/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-ADRO__1d` |
| IDX:AKRA | AKR Corporindo Tbk. | 2181 | 3 | 0.0 | 0.00 | -1.382 | -0.229 | -4.07 | -4.1 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-AKRA__1d` |
| IDX:AMMN | Amman Mineral Internasional Tbk. | 809 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-AMMN__1d` |
| IDX:AMRT | Sumber Alfaria Trijaya Tbk. | 2181 | 1 | 100.0 |  | 0.736 | 2.550 | 0.73 | -1.4 | 4/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-AMRT__1d` |
| IDX:ANTM | Aneka Tambang Tbk. | 2181 | 2 | 50.0 | 0.43 | -0.261 |  | -0.50 | -2.1 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-ANTM__1d` |
| IDX:ASII | Astra International Tbk. | 2180 | 2 | 100.0 |  | 1.916 | -0.557 | 3.77 | -1.5 | 4/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-ASII__1d` |
| IDX:BBCA | Bank Central Asia Tbk. | 2181 | 0 |  |  |  | -0.122 | 0.00 | 0.0 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-BBCA__1d` |
| IDX:BBNI | Bank Negara Indonesia (Persero) Tbk. | 2181 | 2 | 0.0 | 0.00 | -0.931 | -0.302 | -1.82 | -1.8 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-BBNI__1d` |
| IDX:BBRI | Bank Rakyat Indonesia (Persero) Tbk. | 2181 | 0 |  |  |  | 0.004 | 0.00 | 0.0 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-BBRI__1d` |
| IDX:BBTN | Bank Tabungan Negara (Persero) Tbk. | 2181 | 1 | 0.0 | 0.00 | -0.867 | -1.080 | -0.87 | -1.3 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-BBTN__1d` |
| IDX:BMRI | Bank Mandiri (Persero) Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.084 | 0.485 | -1.07 | -1.2 | 2/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-BMRI__1d` |
| IDX:BRPT | Barito Pacific Tbk. | 2181 | 0 |  |  |  | 3.953 | 0.00 | 0.0 | 2/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-BRPT__1d` |
| IDX:BUMI | Bumi Resources Tbk. | 2181 | 1 | 100.0 |  | 4.923 |  | 4.92 | -3.5 | 4/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-BUMI__1d` |
| IDX:CPIN | Charoen Pokphand Indonesia Tbk. | 2180 | 0 |  |  |  | -0.434 | 0.00 | 0.0 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-CPIN__1d` |
| IDX:CUAN | Petrindo Jaya Kreasi Tbk. | 881 | 0 |  |  |  | -0.500 | 0.00 | 0.0 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-CUAN__1d` |
| IDX:DEWA | Darma Henwa Tbk. | 2181 | 3 | 66.7 | 25.95 | 3.562 |  | 10.85 | -1.8 | 4/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-DEWA__1d` |
| IDX:EMTK | Elang Mahkota Teknologi Tbk. | 2181 | 1 | 100.0 |  | 7.570 | -0.455 | 7.52 | -3.1 | 4/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-EMTK__1d` |
| IDX:ESSA | ESSA Industries Indonesia Tbk. | 2180 | 5 | 0.0 | 0.00 | -0.890 | 0.464 | -4.35 | -4.5 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-ESSA__1d` |
| IDX:EXCL | XLSMART Telecom Sejahtera Tbk. | 2181 | 1 | 100.0 |  | 1.436 | 0.072 | 1.43 | -2.2 | 5/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-EXCL__1d` |
| IDX:GOTO | GoTo Gojek Tokopedia Tbk. | 1106 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-GOTO__1d` |
| IDX:HRTA | Hartadinata Abadi Tbk. | 2180 | 4 | 25.0 | 0.29 | -0.348 |  | -1.39 | -2.9 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-HRTA__1d` |
| IDX:ICBP | Indofood CBP Sukses Makmur Tbk. | 2180 | 1 | 100.0 |  | 0.353 | 0.135 | 0.33 | -1.3 | 5/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-ICBP__1d` |
| IDX:INCO | Vale Indonesia Tbk. | 2180 | 2 | 50.0 | 2.57 | 0.732 | -1.331 | 1.31 | -1.9 | 3/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-INCO__1d` |
| IDX:INDF | Indofood Sukses Makmur Tbk. | 2181 | 1 | 0.0 | 0.00 | -0.676 | -0.719 | -0.66 | -1.1 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-INDF__1d` |
| IDX:INDY | Indika Energy Tbk. | 2181 | 0 |  |  |  | -0.079 | 0.00 | 0.0 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-INDY__1d` |
| IDX:INKP | Indah Kiat Pulp & Paper Tbk. | 2180 | 1 | 0.0 | 0.00 | -1.050 | -0.122 | -1.02 | -1.1 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-INKP__1d` |
| IDX:ISAT | Indosat Tbk. | 2181 | 2 | 0.0 | 0.00 | -0.767 | 0.562 | -1.51 | -2.6 | 2/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-ISAT__1d` |
| IDX:ITMG | Indo Tambangraya Megah Tbk. | 2181 | 3 | 33.3 | 1.37 | 0.301 | -0.218 | 0.50 | -1.6 | 3/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-ITMG__1d` |
| IDX:JPFA | Japfa Comfeed Indonesia Tbk. | 2181 | 1 | 100.0 |  | 2.080 | 0.806 | 2.06 | -1.1 | 5/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-JPFA__1d` |
| IDX:KLBF | Kalbe Farma Tbk. | 2181 | 0 |  |  |  | -0.261 | 0.00 | 0.0 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-KLBF__1d` |
| IDX:MAPI | Mitra Adiperkasa Tbk. | 2180 | 1 | 0.0 | 0.00 | -0.331 | -0.283 | -0.33 | -0.6 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-MAPI__1d` |
| IDX:MBMA | Merdeka Battery Materials Tbk. | 855 | 2 | 0.0 | 0.00 | -0.873 | -1.025 | -1.72 | -1.9 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-MBMA__1d` |
| IDX:MDKA | Merdeka Copper Gold Tbk. | 2181 | 1 | 100.0 |  | 0.515 | 0.650 | 0.51 | -2.1 | 5/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-MDKA__1d` |
| IDX:MEDC | Medco Energi Internasional Tbk. | 2181 | 1 | 0.0 | 0.00 | -1.043 | 1.300 | -1.04 | -1.4 | 2/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-MEDC__1d` |
| IDX:NCKL | Trimegah Bangun Persada Tbk. | 859 | 1 | 0.0 | 0.00 | -0.558 |  | -0.56 | -1.6 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-NCKL__1d` |
| IDX:PGAS | Pertamina Gas Negara Tbk. | 2180 | 3 | 33.3 | 2.67 | 0.865 | -0.973 | 2.50 | -2.4 | 3/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-PGAS__1d` |
| IDX:PGEO | Pertamina Geothermal Energy Tbk. | 889 | 0 |  |  |  |  |  |  | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-PGEO__1d` |
| IDX:PTBA | Bukit Asam Tbk. | 2180 | 2 | 50.0 | 0.01 | -0.532 | 1.161 | -1.05 | -1.7 | 2/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-PTBA__1d` |
| IDX:SCMA | Surya Citra Media Tbk. | 2181 | 1 | 100.0 |  | 5.082 | 2.337 | 5.08 | -3.2 | 5/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-SCMA__1d` |
| IDX:TLKM | Telkom Indonesia (Persero) Tbk. | 2180 | 2 | 50.0 | 0.06 | -0.497 | -0.739 | -0.97 | -2.7 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-TLKM__1d` |
| IDX:UNTR | United Tractors Tbk. | 2180 | 3 | 66.7 | 1.05 | 0.019 | 0.156 | 0.05 | -2.2 | 2/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-UNTR__1d` |
| IDX:UNVR | Unilever Indonesia Tbk. | 2181 | 1 | 0.0 | 0.00 | -0.905 | -1.074 | -0.90 | -1.1 | 1/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-UNVR__1d` |
| IDX:WIFI | Solusi Sinergi Digital Tbk. | 1421 | 3 | 0.0 | 0.00 | -0.805 | 2.252 | -2.32 | -3.3 | 2/6 | iterate | `batch.d575990ae58e.idx-52-week-high-hold-v4__IDX-WIFI__1d` |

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
