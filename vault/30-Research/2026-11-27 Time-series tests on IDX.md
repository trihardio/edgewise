---
type: research
status: draft
market: idx
tags: [research, idx, time-series, stationarity, autocorrelation, fat-tails, variance-ratio, cointegration, garch, monte-carlo]
source: claude
updated: 2026-11-27
---
# Time-series tests on IDX (2026-11-27)

Rassam asked what the classic time-series tests say about IDX stocks and the IHSG, and whether any of them gives
Edgewise's IDX strategies a usable edge. Tests come from `src/edgewise/quant/diagnostics.py`
([[Stationarity and Unit Roots]], [[Autocorrelation and Ljung-Box]], [[Fat Tails and Jarque-Bera]],
[[Variance Ratio and Hurst]], [[Cointegration and Pairs]]). GARCH comes from `quant/stochastic.py` ([[Stochastic Models]]).

## Verdict
- **No test gives a new entry or filter that passes in sample and out of sample without cutting the demo gain.**
  [[Market Breadth]] is still the only market filter that does both (reference row below).
- **IHSG GARCH volatility is the one near miss.** Trend trades entered while the IHSG is calm
  (GARCH volatility under about 11.8% a year) earned much less: +0.12R in sample, +0.15R out of sample, against
  +0.38R to +0.42R for the rest. But dropping them cuts total R by 10% in sample and 5% out of sample. On top of
  the breadth filter it cuts total R by 7% out of sample. 141 of the 238 dropped out-of-sample trades come from one
  quarter (2025 Q4). Do not add it as a gate. At most a score point, after a forward test.
- **The textbook mostly holds on IDX,** with one trap. Raw Ljung-Box "finds" autocorrelation in 65% of liquid
  stocks. That is mostly volatility clustering fooling the test. On volatility-scaled returns it drops to 21%, and
  the median lag-1 autocorrelation is +0.009. Yesterday's return does not predict today's in any tradable way.
- **Variance ratios say random walk for most liquid stocks and for the IHSG.** Where they reject, trending
  beats mean-reverting about 3 to 1. Illiquid stocks look mean-reverting because of stale prices, not a real pull.
- **Pairs do not work on IDX.** Only 4 of 18 linked pairs were cointegrated on 2018-2023. All 4 broke in
  2024-2026. Pair trades also need a short leg, which Rassam cannot take.
- **The bootstrap Monte Carlo understates drawdowns** for the trend strategies. Real-order drawdowns sit above the
  shuffle's 95th percentile for 52-Week High Alt v3, v4, Elliott Wave 3 v8, Foreign Accumulation and Intraday
  VWAP Reclaim v3. Trades
  cluster in calendar time (bad market legs). Read the block-bootstrap figure, and treat even that as a floor.

## Data and method
- Daily bars for All IDX from Yahoo through `load_ohlcv` and `closed_bars` (the `breadth.build()` pattern),
  downloaded once on 2026-11-27: 837 of 838 loaded (HEAL had no data). Tests use 2018-01-01 to 2026-11-26.
- "Liquid" = median daily value traded (close x volume) above Rp 5 bn over the last 250 sessions: **165 stocks**
  of the 826 with at least 300 bars.
- IHSG = Yahoo `^JKSE`. LQ45 = Yahoo `^JKLQ45` (index) and `R-LQ45X.JK` (the LQ45 ETF, used in the pairs test).
- Bar sanity: no zero opens. Zero-volume days fell from 26% of stock-days (2018) to 1.4% (2026). Bars with
  high = low fell from 34% to 4%. Yahoo's IHSG open equals the prior close on 45% of 2020 days, 26% of 2022 and
  57% of 2023. Those days are dropped from every overnight and intraday IHSG test.
- Trades: the latest saved batch job of each current `strategies/idx-*.yaml` (`data/results/batch/`). In-sample
  and out-of-sample trades come from the per-stock result files (`data/results/api/batch/`), split at each stock's
  own cut (first 70% of its bars). Counts match the pooled trade files exactly. No batch was rerun.
- Costs: trade R values already include the batch costs (0.40% fees + 2 x 10 bps slippage). The pairs simulation
  charges 0.6% round trip per leg.

## Q1: universe facts

| Test (5% level) | Textbook | Liquid stocks (165) | IHSG 2018-2026 |
|---|---|---|---|
| Ljung-Box(10) on returns, raw | passes | 64.8% reject | rejects (p 0.00002) |
| Ljung-Box(10) on volatility-scaled returns | passes | 20.6% reject | passes (p 0.079) |
| Median lag-1 autocorrelation | ~0 | +0.009 | +0.037 |
| Ljung-Box(10) on squared returns | fails | 98.2% reject | rejects (p 5e-80) |
| Jarque-Bera | rejects | 100% reject | rejects |
| Excess kurtosis | > 0 | median 6.8 (quartiles 4.8 / 9.4) | 13.5 |
| ADF on log price | fails (unit root) | 6.7% reject (about the false-alarm rate) | fails (p 0.33) |
| ADF on returns | rejects | 100% reject | rejects |
| Hurst | 0.5 | median 0.487 | 0.506 |

Volatility-scaled = each return divided by an EWMA volatility known before that bar. The size check below shows
why this matters.

**Size check (Monte Carlo, `quantlab/sizecheck.py`).** 400 simulated random walks with GARCH(1,1) volatility
(alpha 0.15, beta 0.83) and Student-t(4) shocks. They have no autocorrelation by construction. Raw Ljung-Box(10)
rejects 78.5% of them. Ljung-Box on the volatility-scaled returns rejects 4.0%. The robust variance ratio z\* at
q=10 rejects 3.7%. So raw Ljung-Box on returns cannot be read as "direction is predictable" on IDX data.

Variance ratios, liquid stocks (counts of 165; significant at 5% with the robust z\*):

| q | Trending (VR > 1) | Mean-reverting (VR < 1) | Random walk | Median VR |
|---|---|---|---|---|
| 2 | 33 | 11 | 121 | 1.010 |
| 5 | 43 | 13 | 109 | 1.017 |
| 10 | 47 | 13 | 105 | 1.070 |
| 20 | 34 | 12 | 119 | 1.071 |

`regime()` over all four: 92 random walk, 54 trending, 19 mean-reverting. IHSG: VR 1.04 / 1.06 / 1.11 / 1.10 at
q = 2 / 5 / 10 / 20, none significant (p 0.34 to 0.58): random walk. LQ45 index: excess kurtosis 14.6, ADF p 0.52,
all VR not significant, Hurst 0.48.

By liquidity (all 826 stocks with 300+ bars):

| Median value traded | Stocks | LB raw reject | LB scaled reject | Lag-1 autocorr | Excess kurtosis (median) | VR(10) median | VR(10) trend / revert | Flat days (median) |
|---|---|---|---|---|---|---|---|---|
| < Rp 0.5 bn | 414 | 79.5% | 37.7% | -0.011 | 12.4 | 0.900 | 67 / 106 | 27.5% |
| Rp 0.5-5 bn | 247 | 72.1% | n/a | +0.023 | 10.3 | 1.014 | 63 / 17 | 24.6% |
| Rp 5-50 bn | 122 | 63.1% | n/a | +0.011 | 7.1 | 1.063 | 36 / 10 | 15.6% |
| > Rp 50 bn | 43 | 69.8% | 25.6% | -0.002 | 6.0 | 1.080 | 11 / 3 | 10.9% |

IDX quirks seen in the data:
- **Stale prices make illiquid stocks look mean-reverting.** Only the under Rp 0.5 bn bucket has more
  mean-reverting than trending stocks (106 vs 67 at q=10), a median VR(10) of 0.90, and a median Hurst of 0.45.
  Every bucket above Rp 0.5 bn leans trending. Do not build fade setups on that apparent reversion: it comes from
  days with no trades, and the price cannot be traded at.
- **Auto-rejection floor.** Share of stock-days with a return between -6.5% and -7.5%, per 10,000: 56 (2018),
  56 (2019), 313 (2020), 312 (2021), 247 (2022), 126 (2023), 74 (2024), 82 (2025), 179 (2026). Days between -7.5%
  and -8.5% almost vanish in 2021-2022 (2 to 3 per 10,000, against 36 in 2018). This fits a hard lower limit near
  7% in those years. Such a floor cuts the left tail of one day and moves it to the next. That puts autocorrelation
  into the returns and lets prices gap through stops over several days.
- **Fat tails shrink with liquidity** (median excess kurtosis 12.4 down to 6.0), but every bucket is far from
  normal.

## Q2: does a stock's regime before the signal separate winners from losers?
Features from closes ending at signal bar - 1 (daily strategies), or at the last daily close before the entry day
(hourly strategies): VR(10) on 250 bars, Hurst on 500 bars, Ljung-Box Q(10) on 250 returns, lag-1
autocorrelation on 250 returns. Rule fixed in sample: cut at the in-sample terciles and drop the in-sample worst
tercile. Out of sample was then looked at once per feature and group. A feature passes only if the out-of-sample
order holds **and** total R stays similar (Rassam's rule: demo gain first).

**Trend group** (52-Week High Hold v4, v6, Alt v3; Calm Uptrend v2; Elliott Wave 3 v8; pooled). In sample
2,593 trades, +0.414R, total 1,073R. Out of sample 1,762 trades, +0.382R, total 673R.

| Feature | IS tercile cuts | Dropped | IS R low / mid / high | OOS R low / mid / high | OOS total R kept (of 673) | OOS p | Pass? |
|---|---|---|---|---|---|---|---|
| VR(10), 250 bars | 0.805 / 1.118 | low | +0.18 / +0.54 / +0.53 | +0.31 / +0.33 / +0.57 | 455 (-32%) | 0.48 | no: cuts gain |
| Hurst, 500 bars | 0.408 / 0.496 | low | +0.21 / +0.37 / +0.56 | +0.44 / +0.39 / +0.32 | 456 (-32%) | 0.67 | no: reversed |
| Ljung-Box Q(10) | 10.4 / 17.2 | low | +0.26 / +0.36 / +0.63 | +0.25 / +0.45 / +0.42 | 545 (-19%) | 0.23 | no: cuts gain |
| Lag-1 autocorr | -0.056 / +0.038 | mid | +0.41 / +0.23 / +0.60 | +0.31 / +0.38 / +0.52 | 473 (-30%) | 0.97 | no |
| IHSG GARCH vol (Q3) | 0.33 / 0.41 x long run | low | +0.12 / +0.35 / +0.77 | +0.15 / +0.33 / +0.52 | 639 (-5%) | 0.12 | near miss |
| Stock GARCH vol (Q3) | 0.81 / 1.04 x long run | mid | +0.58 / +0.22 / +0.43 | +0.35 / +0.71 / +0.21 | 305 of 586 (-48%) | 0.03 | no: reversed |
| Breadth above 50-day (reference) | 0.40 / 0.53 | low | +0.27 / +0.41 / +0.56 | -0.05 / +1.20 / +0.23 | 685 (+2%) | 0.01 | yes (known) |

The regime features correlate only weakly with breadth (in-sample correlation 0.09 to 0.13). The high-VR and
high-LB terciles did best in sample. Out of sample, VR kept that order but the low tercile is still positive,
so dropping it loses a third of the gain.

**Foreign Accumulation** (in sample 520 trades +0.06R; out of sample 847 trades +0.28R): no regime or GARCH feature
held. Breadth again did (out-of-sample low tercile -0.39R, total R 248 kept vs 237).

**Hourly group** (VWAP Reclaim v3 + RSI-2 Snapback v3; in sample 1,376 trades +0.23R; out of sample 293 trades
+0.13R, total 37R): VR(10), Hurst, Ljung-Box, IHSG GARCH and stock GARCH all failed out of sample. Lag-1
autocorrelation held weakly: stocks with lag-1 autocorrelation below -0.067 earned -0.08R out of sample (82 trades)
against +0.21R for the rest. Total R kept 44 vs 37, p 0.09. One hit at p 0.09 among 21 looks is what chance
gives. Not usable without forward data. Other intraday v3 strategies have too few trades (4 to 66) to test.

## Q3: volatility clustering at the signal bar
GARCH(1,1) fitted on returns up to 2023-12-31 only. The value at a trade is the variance forecast for the entry
day, known at the prior close, divided by the long-run variance. The IHSG fit (from 1990) has alpha 0.153, beta 0.841
and a long-run volatility of 35.8% a year, inflated by 1997-98. So the ratio reads best in plain units:
the in-sample cuts 0.33 and 0.41 equal about **11.8% and 14.7% annualised** IHSG volatility (IHSG realised
2010-2023: 16.6%).

Near-miss details (trend group, IHSG volatility below 11.8% dropped):

| Strategy | OOS total R | Kept | Trades kept / all |
|---|---|---|---|
| 52-Week High Hold Alt v3 | 152.6 | 155.0 | 211 / 242 |
| 52-Week High Hold v4 | 175.5 | 167.5 | 371 / 420 |
| 52-Week High Hold v6 | 174.7 | 169.2 | 307 / 351 |
| Calm Uptrend v2 | 49.6 | 52.8 | 248 / 291 |
| Elliott Wave 3 v8 | 121.1 | 94.0 | 387 / 458 |

- Dropped out-of-sample trades by quarter: 2024 Q1 10, Q3 52, Q4 20; 2025 Q4 141; 2026 Q1 15. The evidence is
  mostly one calm stretch.
- With the breadth filter (above-50 share at least 0.40) already applied: calm-IHSG trades earned +0.14R vs +0.64R
  in sample and +0.21R vs +0.49R out of sample. But total R fell from 843 to 770 in sample and from 685 to 637 out
  of sample. It raises R per trade and lowers the total. Under the demo-gain rule that is not a filter.
- Reading: on IDX, trend entries pay best when the index is moving, not when it is quiet. The stock's own GARCH
  level gave no stable order.

## Q4: pairs and baskets
Fit on 2018-2023, hold on 2024-2026. Johansen on log prices (trace test, 95%). Engle-Granger both directions.
Rolling 2-year windows step 21 sessions; "OOS windows" = windows ending after 2025-06-30 (at least 3/4 in 2024+).

| Basket | Johansen rank 2018-23 (lags 1/2/3) | Rank 2024-26 | Fitted spread in 2024-26: ADF p | Rolling 2y cointegrated, IS / OOS windows |
|---|---|---|---|---|
| Banks BBCA BBRI BMRI BBNI | 1 / 0 / 0, half-life 20 d | 1 / 1 / 0 | 0.43 (broke) | 50% of 64 / 69% of 16 |
| Coal ADRO PTBA ITMG BUMI | 0 / 0 / 0 | 0 | 0.40 | 17% / 38% |
| Telcos TLKM EXCL ISAT | 0 / 0 / 0 | 0 | 0.06 | 2% / 0% |
| Cigarettes GGRM HMSP | 0 / 0 / 0 | 0 | 0.52 | 5% / 0% |
| Nickel INCO ANTM | 0 / 0 / 0 | 0 | 0.46 | 20% / 19% |
| Nickel with NCKL MBMA | history starts 2023-04-18; rank 0 on all common bars | | | |
| IHSG vs R-LQ45X ETF | 0 / 0 / 0 | 0 | 0.40 | 34% / 0% |

The banks' rolling share looks fine only because every window refits its own weights. The 2018-2023 weights stop
reverting in 2024-2026. ADRO's series jumps around the AADI spin-off (+24.6% on 2024-11-29, +19.4% the day before),
so coal pairs with ADRO are unreliable after November 2024.

Engle-Granger on 2018-2023 passed (either direction, 5%) for only 4 of 18 pairs. All 4 failed in 2024-2026:

| Pair | EG p 2018-23 | EG p 2024-26 |
|---|---|---|
| BBCA / BBRI | 0.033 / 0.047 | 0.64 / 0.17 |
| PTBA / ITMG | 0.025 / 0.082 | 0.14 / 0.08 |
| EXCL / ISAT | 0.032 / 0.88 | 0.63 / 0.58 |
| IHSG / R-LQ45X | 0.16 / 0.011 | 0.84 / 0.65 |

Spread trade: spread = log y - beta log x with the 2018-2023 beta. z from a 60-session rolling mean and sd (fixed,
not tuned). Signal at the close, fill at the next open on both legs. Enter |z| > 2, exit when z crosses 0, stop at
|z| > 4. 0.6% round trip per leg. Long-only version buys only the cheap leg (y when z < -2, x when z > 2).

| Set | Version | IS trades / win / mean | OOS trades / win / mean |
|---|---|---|---|
| 4 pairs cointegrated in 2018-23 | long-short | 96 / 44% / -0.41% | 52 / 60% / +0.86% |
| 4 pairs cointegrated in 2018-23 | long-only | 96 / 55% / +2.35% | 52 / 54% / -0.24% |
| all 18 pairs | long-short | 433 / 59% / -0.15% | 208 / 64% / +0.43% |
| all 18 pairs | long-only | 433 / 57% / +2.40% | 208 / 51% / +1.00% |

The long-short version loses in sample, so it would never have been chosen. Rassam cannot short on IDX anyway.
The long-only version is not a pairs edge: it is a long stock position, so its result carries the stock's own
drift. With 8 to 17 out-of-sample trades per pair, no single pair says anything.

## Q5: may the Monte Carlo shuffle trades?
`trade_series` on out-of-sample R in entry order. Drawdowns use 1% risk per trade, compounded in sequence, the
same as `backtest/montecarlo.py` (2,000 runs, seed 11).

| Strategy | OOS trades | Mean R | LB(5) p | LB(20) p | Excess kurtosis | Real-order max DD | Shuffle DD p50 / p95 | Block DD p95 |
|---|---|---|---|---|---|---|---|---|
| 52-Week High Hold Alt v3 | 242 | +0.63 | 0.17 | **0.002** | 13.4 | **38.9%** | 17.5 / 28.9 | 37.7 |
| 52-Week High Hold v4 | 423 | +0.41 | 0.14 | 0.21 | 32.2 | **40.6%** | 22.0 / 35.4 | 44.6 |
| 52-Week High Hold v6 | 354 | +0.49 | 0.48 | 0.92 | 30.4 | 32.8% | 19.6 / 33.1 | 39.0 |
| Calm Uptrend v2 | 291 | +0.17 | 0.99 | 1.00 | 104.8 | 24.0% | 17.4 / 30.9 | 32.7 |
| Elliott ABC Pullback v2 | 77 | +0.23 | 0.85 | 0.29 | 26.1 | 15.1% | 14.1 / 26.1 | 23.9 |
| Elliott Wave 3 v8 | 459 | +0.26 | **0.002** | **0.048** | 51.4 | **57.1%** | 29.3 / 47.5 | 52.6 |
| Foreign Accumulation | 851 | +0.28 | 0.97 | **0.030** | 131.7 | **50.9%** | 19.4 / 30.7 | 37.3 |
| Harmonic PRZ Swing v2 | 34 | +0.45 | 0.69 | n/a | 2.8 | 3.8% | 5.0 / 9.6 | 9.5 |
| Intraday Gap-Down Reversal v3 | 51 | +0.36 | 0.20 | 0.16 | 2.3 | 3.0% | 4.5 / 8.8 | 7.7 |
| Intraday Opening-Range Break v3 | 66 | +0.33 | 0.40 | 0.78 | 4.0 | 4.9% | 6.5 / 12.5 | 10.2 |
| Intraday Prior-Day-High Break v3 | 62 | +0.19 | 0.64 | 0.38 | 1.8 | 7.7% | 8.2 / 16.2 | 15.9 |
| Intraday RSI-2 Snapback v3 | 93 | +0.15 | 0.72 | 0.34 | 2.7 | 10.4% | 9.5 / 18.5 | 20.0 |
| Intraday Squeeze Release v3 | 50 | +0.04 | 0.20 | 0.13 | 1.7 | 7.6% | 8.6 / 16.4 | 15.3 |
| Intraday Sweep Reclaim v3 | 119 | +0.15 | 0.61 | 0.75 | 12.3 | 8.1% | 8.8 / 16.3 | 15.8 |
| Intraday VWAP Reclaim v3 | 205 | +0.16 | 0.37 | 0.25 | 2.9 | **20.0%** | 11.0 / 19.6 | 23.2 |

Intraday ABCD Reversal v3 has 4 out-of-sample trades: not tested.

- The trade-by-trade shuffle (`simulate`) understates drawdowns for the daily trend strategies. Five real-order
  drawdowns are at or above its 95th percentile.
- The streaks are long. Ljung-Box at 5 lags (the `trade_series` default) catches only Elliott Wave 3 v8. At 20
  lags it also catches Alt v3 and Foreign Accumulation. Daily trades overlap in time, so a bad month gives many
  losers in a row.
- The block bootstrap (`simulate_blocks`) comes close for most strategies, but still sits under the real order
  for Foreign Accumulation (37.3% vs 50.9%) and Elliott Wave 3 v8 (52.6% vs 57.1%).
- Tails: daily trend strategies have excess kurtosis of 13 to 132 (a few huge winners carry the result). Hourly
  strategies have 2 to 12.

## Q6: other checks (IHSG; in sample 2010-2023, out of sample 2024-2026)
Each predictor is known before the return it predicts. "Sign" = go long when the predictor is positive and short
when negative, gross bps per day, before costs. A 0.6% round trip costs 60 bps.

| Predictor -> target | IS corr (p) | OOS corr (p) | IS / OOS sign bps |
|---|---|---|---|
| Close-to-close lag 1 | +0.027 (0.11) | +0.061 (0.11) | 2.2 / 4.7 |
| Yesterday's open-to-close -> today's gap | +0.081 (0.000) | +0.125 (0.001) | 1.0 / 3.0 |
| Today's gap -> today's open-to-close | +0.141 (0.000) | +0.036 (0.35) | 19.0 / -1.6 |
| Open-to-close lag 1 | +0.006 (0.74) | -0.007 (0.86) | 2.0 / 0.4 |
| S&P 500 prior US session -> IDX gap | +0.461 (0.000) | +0.320 (0.000) | 12.4 / 16.5 |
| S&P 500 prior US session -> IDX open-to-close | +0.180 (0.000) | +0.016 (0.67) | 13.3 / 2.8 |
| USD/IDR prior day -> IDX open-to-close | -0.013 (0.45) | +0.026 (0.50) | -1.7 / -0.8 |

- The US session explains much of the IDX opening gap, in and out of sample. A cash buyer cannot trade the gap;
  it is already priced at the open. After the open, the US signal is gone (out-of-sample correlation 0.016). Use it
  to expect the gap, not to trade.
- "Gap continues into the session" was real in 2010-2023 (+19 bps) and is gone in 2024-2026.
- Day of week (close-to-close): Monday -12.8 bps in sample (p 0.003), -9.2 bps out of sample (p 0.42). Same sign,
  not significant, and far below costs. Turn of month (last day + first 3): +8.1 vs +2.5 bps in sample (p 0.22),
  -11.5 vs -3.2 out of sample. Nothing.

## Out-of-sample looks
22 in total: 7 features x 3 groups in Q2/Q3 (21, including the breadth reference rows), plus 1 for breadth +
IHSG GARCH together. Q4 pairs: one look at 2024-2026 per basket and pair, with every rule fixed before. Q5 is
descriptive (no rule chosen). Q6: one look per row.

## Proposal
No new gate. If Rassam wants to track the near miss, it needs a new DSL function first (`expr.py` has `breadth()`
but no index series), with a causality test. It should count only as a score point and be forward-tested:

```yaml
# proposal only, not wired: needs index_garch_vol() in expr.py + a causality test
confluences:
  - index_garch_vol("^JKSE") >= 11.8   # IHSG GARCH(1,1) forecast for the next session, % a year, fitted before 2024
```

For Monte Carlo reports on daily IDX trend strategies, quote the block bootstrap, and say it may still be low.

## Not tested
- Hourly bars for the universe (not downloaded). Intraday features used daily bars only.
- Other intraday v3 strategies and Elliott ABC v2 / Harmonic v2 in Q2 (too few trades).
- Basket (Johansen-weight) spread trades. Only pairs were simulated.
- A drift benchmark for the long-only pair version (is buying the cheap leg better than buying it at random?).
- Tick size and lot rounding in the pairs simulation.
- Lead-lag with ES futures in Asian hours (`ES=F` was downloaded, but its daily stamp does not show what was known
  at the IDX open).
- Whether the 2020-2022 floor near -7% matches the exact IDX rule dates (only the data pattern was measured).

Scripts and raw outputs: scratch `quantlab/` of the 2026-11-27 session (not in the repo).

## Applied (2026-11-27, D-084)
- `diagnostics.py` now runs Ljung-Box on returns scaled by a causal EWMA volatility (lambda 0.94), as this note proposed;
  the raw figure is kept as `lb_returns_raw`. `trade_series` uses 20 lags (was 5). Test: `tests/test_diagnostics.py`.
- The Tester's Monte Carlo has a "Streaks" model (circular block bootstrap) and every report shows the independence
  check. No regime feature was added to any strategy.
