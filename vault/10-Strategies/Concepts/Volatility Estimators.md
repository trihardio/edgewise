---
type: concept
status: draft
family: Quant
aliases: ['Range-based volatility', 'Yang-Zhang', 'Parkinson volatility', 'Garman-Klass', 'Rogers-Satchell', 'Historical volatility', 'EWMA', 'Historical Volatility', 'RiskMetrics']
detector: edgewise.ta.volatility (close_to_close, parkinson, garman_klass, rogers_satchell, gkyz, yang_zhang)
tags: [concept, quant, volatility]
source: claude
updated: 2026-11-24
---
# Volatility Estimators

## Definition
A volatility estimator turns recent bars into one number: how much price moves per bar, here annualised in %.
**Close-to-close** uses only closes. **Range-based** estimators also use each bar's open, high and low. The high and low
show how far price travelled inside the bar, so the same number of bars gives a less noisy estimate. The trade-off is
that each range estimator assumes something about the price path. When that assumption fails, the estimate is biased.

Notation, per bar, all in logs: o = ln(open), h = ln(high), l = ln(low), c = ln(close), c₋₁ = the previous close.
"mean" and "var" run over the last n bars. Annual % = 100 × √(per-bar variance × ppy).

| Estimator | Per-bar variance | DSL |
|---|---|---|
| Close-to-close | var(c − c₋₁) (sample variance, n − 1) | `hist_vol(close, n, ppy)` |
| Parkinson (1980) | mean((h − l)²) / (4 ln 2) | `parkinson_vol(n, ppy)` |
| Garman-Klass (1980) | mean(½(h − l)² − (2 ln 2 − 1)(c − o)²) | `gk_vol(n, ppy)` |
| Rogers-Satchell (1991) | mean((h − c)(h − o) + (l − c)(l − o)) | `rs_vol(n, ppy)` |
| GK-YZ | mean((o − c₋₁)² + ½(h − l)² − (2 ln 2 − 1)(c − o)²) | `gkyz_vol(n, ppy)` |
| Yang-Zhang (2000) | var(o − c₋₁) + k·var(c − o) + (1 − k)·RS, k = 0.34 / (1.34 + (n + 1)/(n − 1)) | `yz_vol(n, ppy)` |

GK-YZ is Garman-Klass plus the squared overnight return. It is a common practitioner extension; no paper for it was
checked here. For Yang-Zhang, k(20) = 0.139, so 86% of its intraday part is Rogers-Satchell.

## What each one assumes
| | Drift | Opening gaps | Other |
|---|---|---|---|
| Close-to-close | handled (demeaned) | included | the noisiest |
| Parkinson | assumes none: reads **high** in a trend | **missed** | |
| Garman-Klass | assumes none: reads high in a trend | **missed** | a bar's term can be negative (the window is clipped at 0) |
| Rogers-Satchell | any drift | **missed** | reads **0** on a bar that opens at one extreme and closes at the other |
| GK-YZ | assumes none | included | |
| Yang-Zhang | any drift | included | needs n ≥ 2; treats overnight and intraday moves as independent |

All the range estimators assume trading is continuous inside the bar and that the recorded high and low are the true
extremes. A coarse path or coarse ticks break that.

## Objective detection rule
`edgewise.ta.volatility`: each estimator is `(df, n=20, periods_per_year=365) → pd.Series` of annualised %. A value uses
only the bar's own OHLC and the previous close, so the rolling series is causal (no lookahead). DSL names are in the table
above. Defaults: n = 20, ppy = 365.

## Parameters
| Name | Default | Notes |
|---|---|---|
| n | 20 | bars in the window; Yang-Zhang needs n ≥ 2 (`yz_k` raises below that) and n + 1 bars of warm-up |
| ppy | 365 | 365 for daily crypto, 2190 for 4h crypto, 242 for IDX daily, 252 for US daily. ppy scales the level, not rankings |
| alpha (Yang-Zhang) | 1.34 | the paper's value; not exposed in the DSL |

## Measured (2026-11-24): simulation with a known σ
`scripts/vol_estimators_study.py`, numbers in `assets/concepts/volatility/numbers.json`. Each world is 40 independent
series × 1000 bars. Each bar is a **2000-step** random walk, so the high and low are close to the true path extremes.
n = 20 and 1,960 non-overlapping windows per world. "σ̂/σ" is the mean estimate over the true close-to-close σ (gap
included). "Efficiency" is MSE(close-to-close) ÷ MSE(estimator) of the variance estimate around the truth. It counts bias
as well as noise.

| Estimator | No drift, no gaps: σ̂/σ · eff. | Real-size drift (0.15σ a bar) | Strong drift (2σ a bar) | Opening gaps (1/3 of variance) |
|---|---|---|---|---|
| Close-to-close | 0.99 · 1.00 | 0.99 · 1.00 | 0.99 · 1.00 | 0.99 · 1.00 |
| Parkinson | 0.98 · 4.99 | 0.99 · 5.01 | **1.56 · 0.05** | **0.80 · 0.79** |
| Garman-Klass | 0.98 · 7.28 | 0.98 · 6.95 | **1.21 · 0.44** | **0.80 · 0.78** |
| Rogers-Satchell | 0.98 · 6.06 | 0.98 · 5.51 | 0.97 · 4.42 | **0.80 · 0.77** |
| GK-YZ | 0.98 · 7.28 | 0.98 · 6.95 | **1.21 · 0.44** | 0.98 · 6.33 |
| Yang-Zhang | 0.98 · 6.94 | 0.98 · 6.54 | 0.97 · 5.33 | 0.99 · 5.99 |

![[assets/concepts/volatility/estimators-simulation.png]]

- **The textbook ordering holds when the assumptions hold.** Pure variance efficiency with no drift and no gaps:
  Parkinson 5.18 ± 0.10, Garman-Klass 8.17 ± 0.25, Rogers-Satchell 6.69 ± 0.29, Yang-Zhang 7.52 ± 0.23 (± one standard
  error over 10 blocks). Meilijson quotes 7.4 for Garman-Klass against a single-period close-to-close. The baseline here
  is a 20-bar demeaned sample variance (19 degrees of freedom), which puts these ratios about 20/19 = 5% higher.
  Parkinson's own paper says the method is "about 2½–5 times better, depending on how you choose to measure the
  difference".
- **Drift breaks Parkinson and Garman-Klass, but only at drift sizes real data does not show.** The median 20-day
  |mean return| / σ on the six real symbols below is 0.12–0.18 a bar. At 0.15σ, Parkinson reads 0.99σ. At 2σ, it reads 1.56σ.
- **Gaps break every estimator that ignores the open.** With a third of the variance overnight, Parkinson, Garman-Klass
  and Rogers-Satchell all read 0.80σ (theory: √(2/3) = 0.82, less discretisation). They also lose to close-to-close on MSE.
- **Yang-Zhang is the most efficient estimator only in the strong-drift world.** It is the one estimator that survives
  both drift and gaps. At real drift sizes, Garman-Klass (no gaps) and GK-YZ (gaps) are more efficient than it.
- With Gaussian increments, close-to-close's σ̂/σ of 0.99 is Jensen's inequality: the variance estimate is unbiased (1.00),
  and its square root reads slightly low.

**Discretisation.** The highs and lows of a path sampled at a few points understate the true extremes, so range
estimators read low:

| Steps a bar | 100 | 400 | 2000 | 6400 |
|---|---|---|---|---|
| Rogers-Satchell, strong drift (σ̂/σ) | 0.853 | 0.933 | 0.976 | 0.984 |
| Parkinson, no drift (σ̂/σ) | 0.934 | 0.970 | 0.982 | 0.992 |

Real bars have the same problem when ticks are coarse relative to the daily move (see Pitfalls). For a driftless walk,
the mean range is √(8/π)σ = 1.596σ. The 2000-step simulation gives 1.571σ.

## Measured (2026-11-24): real daily data
Free data through `load_ohlcv`: Binance spot for crypto (2019-01-01 → 2026-11-22, 2,883 bars) and Yahoo for IDX and
SPY (dividend-adjusted, 2019-01-02 → 2026-11-20, 1,903–1,984 bars). Yahoo fills IDX holidays with flat zero-volume bars
(13–15 per name); those bars are dropped.

**Average level against close-to-close, and why**

| Symbol (ppy) | Overnight share of variance | corr(gap, body) | Days RS = 0 | Parkinson | Garman-Klass | Rogers-Satchell | GK-YZ | Yang-Zhang |
|---|---|---|---|---|---|---|---|---|
| BINANCE:BTCUSDT (365) | 0.000 | 0.02 | 0.0% | 1.06 | 1.08 | 1.09 | 1.08 | 1.08 |
| BINANCE:ETHUSDT (365) | 0.000 | −0.01 | 0.0% | 1.05 | 1.06 | 1.07 | 1.06 | 1.06 |
| IDX:BBCA (242) | 0.336 | −0.12 | 8.9% | **0.86** | **0.84** | **0.86** | 1.04 | 1.06 |
| IDX:BBRI (242) | 0.318 | −0.08 | 5.9% | **0.84** | **0.82** | **0.82** | 1.00 | 1.00 |
| IDX:TLKM (242) | 0.315 | −0.10 | 4.8% | **0.87** | **0.85** | **0.86** | 1.02 | 1.02 |
| US:SPY (252) | 0.431 | 0.03 | 0.1% | **0.79** | **0.79** | **0.80** | 1.02 | 1.02 |

- **IDX: the range-only estimators read 13–18% below close-to-close.** A third of IDX variance happens overnight (open
  vs previous close), and they cannot see it. On SPY, 43% of the variance is overnight, and they read 20–21% low.
- **Crypto: the range estimators read 5–9% *above* close-to-close.** A Binance daily bar opens at the previous close, so
  no gap is missed. The intraday range is bigger than the close-to-close moves imply. Intraday moves that reverse before
  the close (long wicks) would do this. That cause is not measured here.
- **IDX: Yang-Zhang reads up to 6% above close-to-close on average.** Overnight moves on IDX are partly reversed during
  the day (corr −0.08 to −0.12), so var(gap) + var(body) is 1.08–1.13 × var(close-to-close). Yang-Zhang adds the two
  as if they were independent. Its biggest overshoot on BBCA: 82.2% vs 54.8% on 2020-03-24.
- **IDX: Yang-Zhang can also miss a crash day.** On 4.8–8.9% of IDX days, the bar opens at one extreme and closes at the
  other, so Rogers-Satchell is exactly 0 for that bar. BBCA on 2026-10-16: open 5825 = high, close 5175 = low, −16.0%
  close-to-close. Yang-Zhang gives 86% of its intraday weight to Rogers-Satchell, so that day barely registers. On
  2026-10-29, close-to-close read 78.3% and Yang-Zhang read 48.0%.

![[assets/concepts/volatility/estimators-idx-bbca.png]]

**Forecasting the next 20 days.** Each estimator's value at day t (n = 20) is the forecast. The target is the realised
close-to-close variance of days t+1..t+20 (mean of squared log returns × ppy). The script asserts that the target uses
only returns after day t. Every day is a forecast origin (1,863–2,843 per symbol, 93–142 independent 20-day windows).
**QLIKE** = y/f − ln(y/f) − 1 on variance. It punishes forecasts that are too low more than forecasts that are too high.
**RMSE** is on volatility in percentage points and is symmetric. t = Diebold-Mariano against close-to-close, with
Newey-West (19 lags) for the overlapping targets. Positive t means the estimator beat close-to-close; |t| > 1.96 is
significant at 5%.

QLIKE (lower is better), t against close-to-close in brackets:

| Symbol | Close-to-close | Parkinson | Garman-Klass | Rogers-Satchell | GK-YZ | Yang-Zhang | Best |
|---|---|---|---|---|---|---|---|
| BTCUSDT | 0.667 | 0.501 (4.3) | **0.482** (4.1) | 0.489 (3.6) | **0.482** (4.1) | 0.493 (3.8) | GK |
| ETHUSDT | 0.512 | 0.366 (5.1) | 0.349 (4.8) | 0.351 (4.3) | **0.349** (4.8) | 0.355 (4.5) | GK-YZ |
| BBCA | 0.554 | 0.615 (−1.5) | 0.679 (−2.4) | 0.661 (−2.1) | 0.427 (3.5) | **0.415** (3.6) | YZ |
| BBRI | 0.474 | 0.579 (−2.3) | 0.658 (−2.6) | 0.668 (−2.5) | 0.379 (1.7) | **0.378** (1.7) | YZ |
| TLKM | 0.510 | 0.519 (−0.3) | 0.500 (0.3) | 0.481 (0.9) | **0.367** (3.1) | 0.373 (3.1) | GK-YZ |
| SPY | 0.637 | 1.047 (−1.8) | 1.056 (−1.8) | 1.046 (−1.8) | 0.530 (3.3) | **0.523** (3.6) | YZ |

Mean QLIKE rank over the six symbols (1 is best): GK-YZ 1.67 · Yang-Zhang 2.17 · Garman-Klass 4.0 · Rogers-Satchell 4.0 ·
close-to-close 4.33 · Parkinson 4.83.

RMSE (volatility points), t against close-to-close in brackets:

| Symbol | Close-to-close | Parkinson | Garman-Klass | Rogers-Satchell | GK-YZ | Yang-Zhang |
|---|---|---|---|---|---|---|
| BTCUSDT | 31.39 | **30.32** (1.4) | 30.52 (0.8) | 31.11 (0.2) | 30.52 (0.8) | 30.85 (0.5) |
| ETHUSDT | 39.41 | 36.93 (1.7) | **36.83** (1.3) | 37.46 (0.9) | 36.83 (1.3) | 37.30 (1.1) |
| BBCA | 13.17 | **12.74** (1.1) | 13.15 (0.0) | 13.44 (−0.4) | 13.41 (−0.4) | 13.59 (−0.6) |
| BBRI | 14.30 | **14.10** (0.4) | 14.52 (−0.3) | 14.76 (−0.7) | 14.32 (0.0) | 14.47 (−0.3) |
| TLKM | 15.43 | 13.99 (2.0) | 13.75 (2.2) | **13.66** (2.3) | 14.37 (1.2) | 14.64 (0.9) |
| SPY | 10.88 | **10.09** (0.8) | 10.11 (0.8) | 10.12 (0.9) | 10.71 (0.9) | 10.72 (0.8) |

What this says:
- **On QLIKE, the estimators that read the open win wherever there is an overnight gap.** On IDX and SPY, Yang-Zhang and
  GK-YZ beat close-to-close with t = 3.1–3.6 (BBRI only 1.7, not significant). The range-only estimators *lose* to
  close-to-close significantly on BBRI (all three) and on BBCA (Garman-Klass, Rogers-Satchell; t −2.1 to −2.6), because
  they forecast too low.
- **On crypto, every range estimator beats close-to-close** (t 3.6–5.1). Yang-Zhang ranks 4th of 6 on both coins,
  behind Garman-Klass and GK-YZ. With no gap, Yang-Zhang is mostly Rogers-Satchell.
- **Yang-Zhang is not better than the simpler GK-YZ.** The two are within 0.012 QLIKE of each other on every symbol, and
  GK-YZ has the better mean rank. This matches Korkusuz (Empirical Economics, online 2025) on G7 indices: Garman-Klass
  was the most robust, and Yang-Zhang was "generally the worst-performing" range estimator. Their target and setup differ
  (realised variance from intraday data).
- **On RMSE, almost nothing is significant.** A range-only estimator has the lowest RMSE on all six symbols, even where it
  reads 14–21% low. The only significant wins are on TLKM (t 2.0–2.3). RMSE rewards a less noisy forecast and forgives a
  low level, while QLIKE punishes the low level. The loss you pick decides the winner, so pick the loss that matches the
  use (see below).
- **Every estimator explains little of the next 20 days.** The Mincer-Zarnowitz R² (squared correlation of forecast and
  outcome) is 0.11–0.24 on every symbol. On SPY, all six are 0.233–0.238. Volatility moves faster than a 20-day trailing
  window. The choice of estimator matters less than that fact.

## Practical guidance for Edgewise
- **Crypto 24/7 (Binance daily or 4h):** use `gk_vol(n, 365)` or `gkyz_vol(n, 365)`. They are the same here because the gap is
  0, and they had the best QLIKE on BTC and ETH. Use ppy 2190 on 4h bars (4h was not measured). Drift does not matter
  at real trend sizes. These read 5–9% above `hist_vol`, so a threshold tuned on one does not carry over to the other.
- **IDX (overnight gaps, coarse ticks):** use `yz_vol(n, 242)` or `gkyz_vol(n, 242)`. **Do not use `parkinson_vol`, `gk_vol`
  or `rs_vol` alone on IDX.** They read 13–18% low and forecast worse than `hist_vol`. On days that open at one extreme
  and close at the other (5–9% of IDX days), Yang-Zhang under-reads, and `hist_vol` or `gkyz_vol` sees the move. A
  conservative risk input is max(`yz_vol`, `hist_vol`). That rule is an idea and has not been backtested.
- **US stocks:** same as IDX, with ppy 252. 43% of SPY variance is overnight.
- **Yang-Zhang needs n ≥ 2** and n + 1 bars of history. There is no single-bar Yang-Zhang.
- **Stops: keep ATR.** `atr(n)` is in price units and uses the true range, so a stop can be set directly from it. The
  estimators above give annualised % for volatility targeting, regime filters and comparing symbols. Measured conversion:
  the median ATR(14) / close is **1.58 daily σ** on BTC and ETH (a driftless walk gives 1.60) and **1.39–1.45 daily σ** on
  IDX and SPY. So a 2 × ATR stop is about 3.2 daily σ on crypto and 2.8–2.9 daily σ on IDX and SPY.
- **Sizing by volatility:** use QLIKE-style thinking. An under-estimate of risk costs more than an over-estimate, so on gappy
  markets avoid the range-only estimators even though their RMSE looks good.

## Variants and where schools disagree
- **Yang-Zhang k:** the module uses the paper's α = 1.34 (`yz_k(n, alpha)`). Other α values were not tested.
- **GK-YZ vs Yang-Zhang:** GK-YZ is not drift-robust. Yang-Zhang is, but it relies on Rogers-Satchell. On real daily data,
  the drift advantage did not show up (see above).
- **Newer estimators:** Meilijson shows an estimator slightly more efficient than Garman-Klass (7.73 vs 7.4). It is not
  in Edgewise.
- **Forecast vs measurement:** the literature disagrees mostly because papers use different targets and losses.
  Korkusuz, Kambouroudis & McMillan (2023) found that in a HAR model on G7 indices "no single model dominates" and that
  overnight volatility was the most consistent addition.

## Pitfalls
- **Missing the overnight move:** Parkinson, Garman-Klass and Rogers-Satchell on any market with an opening gap.
- **Coarse ticks:** IDX ticks are Rp25 above Rp5,000 (`config/markets.yaml`), about 0.5% at BBCA's price in November 2026,
  against a daily σ of roughly 1.5%. Bars that open or close exactly at the high or low then become common, which hits
  Rogers-Satchell and Yang-Zhang. The bias that bid-ask bounce adds to the range was not measured.
- **Flat holiday bars:** Yahoo's IDX data has zero-volume bars with open = high = low = close on holidays. They add fake
  zero returns and zero ranges. Drop them before estimating.
- **Annualisation:** a wrong ppy scales every level. Use 365 for crypto daily, 242 for IDX and 252 for US.
- **Comparing levels:** do not compare an estimator's threshold across estimators or markets without the level table above.
- **No lookahead:** the estimators are causal. A forecast test must score the value at t only against returns after t.

## Data required
OHLC bars (volume not needed). The open must be a real opening price: Yang-Zhang and GK-YZ read the gap from it.

## Used by
No strategy uses these yet (checked `strategies/*.yaml` on 2026-11-24). See [[Indicators]] for ATR and the other
volatility tools, [[Stochastic Calculus for Trading]] for the random-walk model the estimators assume, and
[[Probability and Statistics for Trading]] for the fat tails that make 20-day estimates noisy. Map: [[Quant]].

## Sources
- Parkinson, M. (1980). The Extreme Value Method for Estimating the Variance of the Rate of Return. *Journal of Business*
  53(1), 61–65. https://econpapers.repec.org/RePEc:ucp:jnlbus:v:53:y:1980:i:1:p:61-65
- Garman, M. B. & Klass, M. J. (1980). On the Estimation of Security Price Volatilities from Historical Data. *Journal of
  Business* 53(1), 67–78. https://econpapers.repec.org/RePEc:ucp:jnlbus:v:53:y:1980:i:1:p:67-78
- Rogers, L. C. G. & Satchell, S. E. (1991). Estimating Variance From High, Low and Closing Prices. *Annals of Applied
  Probability* 1(4), 504–512. https://projecteuclid.org/euclid.aoap/1177005835
- Yang, D. & Zhang, Q. (2000). Drift-Independent Volatility Estimation Based on High, Low, Open, and Close Prices.
  *Journal of Business* 73(3), 477–491. https://econpapers.repec.org/RePEc:ucp:jnlbus:v:73:y:2000:i:3:p:477-91
- Meilijson, I. The Garman-Klass volatility estimator revisited. arXiv:0807.3492. https://arxiv.org/abs/0807.3492
  (the source of the 7.4 and 7.73 efficiency figures)
- Korkusuz, B. (online 2025). Is complexity always better? A model-free assessment of range-based volatility
  estimators. *Empirical Economics*. https://link.springer.com/article/10.1007/s00181-025-02873-3 (abstract read)
- Korkusuz, B., Kambouroudis, D. & McMillan, D. G. (2023). Do extreme range estimators improve realized volatility
  forecasts? Evidence from G7 Stock Markets. *Finance Research Letters* 55(B).
  https://ideas.repec.org/a/eee/finlet/v55y2023ipbs1544612323003641.html (abstract read)

Only metadata and abstracts were checked (2026-11-24), except Parkinson's 2½–5× claim, which comes from his
introduction. The full papers were not read.

## Connections (2026-11-27)
- **Clustering:** the estimators are useful because volatility clusters. Squared-return Ljung-Box rejects for 98.2% of liquid IDX stocks ([[2026-11-27 Time-series tests on IDX]]). See [[Autocorrelation and Ljung-Box]]. The same note divides returns by an EWMA volatility known before the bar to get clean tests.
- **Tails make 20-day estimates noisy:** IDX median excess kurtosis is 6.8 ([[2026-11-27 Time-series tests on IDX]]). See [[Fat Tails and Jarque-Bera]].
- **Bar quality on IDX:** the research note found bars with high = low fell from 34% (2018) to 4% (2026) of stock-days, which feeds the range-estimator bias described here.
- **Sizing:** the estimators feed [[Volatility Targeting and Managed Portfolios]] and [[Range Forecast]]. [[Idiosyncratic Volatility Puzzle]] uses a different volatility (the residual after beta).
- **Use:** backs stop and size inputs. IDX and US: yz_vol or gkyz_vol; crypto: gk_vol. Measured here (simulation and six real symbols, forecasting the next 20 days). No strategy uses them yet.
- **GARCH vs these estimators (2026-12-05):** the next-day variance forecast of [[GARCH]] is scored against EWMA and the 21-day window in [[2026-12-05 GARCH forecasts, measured]], with the Parkinson range as one of the two proxies for realised variance.
