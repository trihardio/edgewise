---
type: concept
status: draft
family: Quant
aliases: ['Jarque-Bera', 'JB test', 'Fat tails', 'Excess kurtosis', 'Skewness', 'Normality test']
detector: edgewise.quant.diagnostics:jarque_bera, trade_series
tags: [concept, quant, statistics, risk, tails]
source: claude
updated: 2026-11-27
---
# Fat Tails and Jarque-Bera

## Definition
A normal distribution has no skew and a fourth moment of 3. Market returns do not follow it: they have far more extreme
days than a bell curve predicts. The **Jarque-Bera (JB) test** checks the two shape numbers against the normal.

$$S = \frac{E[(X-\mu)^3]}{\sigma^3},\qquad K = \frac{E[(X-\mu)^4]}{\sigma^4}$$

$$JB = \frac{T}{6}\left(S^{2} + \frac{(K-3)^{2}}{4}\right)\;\sim\;\chi^{2}_{2}\ \text{under normality}$$

- $S$: skewness. Negative = a longer left tail (crashes bigger than rallies).
- $K - 3$: **excess kurtosis**. 0 for a normal. Positive = fat tails, more mass far from the mean.
- $H_0$: the data are normal. Large JB, small p value: reject.

## What to expect
Daily equity, crypto and forex returns **reject almost always**. Excess kurtosis is typically well above 0 and
skewness is usually negative for indices. The size is what to read. Edgewise measured these on IDX data:
[[2026-11-27 Time-series tests on IDX]].

## Read the size, not only the p value
JB scales with $T$. With a large sample (thousands of daily bars) a tiny, harmless departure from normal gives
p = 0.0000. So:

| Reading | Meaning |
|---|---|
| p < 0.05 and excess kurtosis near 0 to 1 | Rejects on sample size. Normal is a fair working model. |
| p < 0.05 and excess kurtosis of 3 or more | Real fat tails. Do not use a normal model. |
| Excess kurtosis above 10 | Gaps and jump days dominate. Think of the worst day, not the typical day. |

(The 1 / 3 / 10 bands are rules of thumb, not measured thresholds.) The code reports `excess_kurtosis` and `skew` next
to the p value for that reason.

## Why it matters
Fat tails are the gap between the normal model and the real world. Two models exist to close it:
- **Student t** distribution: one extra parameter (degrees of freedom) fattens the tails.
- **GARCH** ([[Stochastic Models]]): volatility changes over time, and mixing calm and wild days produces fat tails
  even if each day is normal. This is the link with [[Autocorrelation and Ljung-Box]]: squared returns are
  autocorrelated, and that clustering is one cause of the kurtosis.
- Jump models ([[Stochastic Models]]) add occasional large moves.

## Consequences for trading
- **Stops and gaps.** A stop at 3% does not lose 3% when the price opens 8% lower. On IDX, with auto-rejection limits,
  and on any overnight gap, the loss can be bigger than planned. Size so that a gap through the stop is survivable.
- **Position sizing.** Risk per trade built from "2 standard deviations" understates the real tail. Keep a margin or
  size from an empirical worst case rather than a normal quantile.
- **Value-at-Risk.** A normal 99% VaR is too small at the tail. Use historical simulation or a fitted Student t.
- **Monte Carlo.** A bootstrap of actual trade results keeps the tails the data has. A Monte Carlo that draws R from a
  normal does not and flatters the strategy. Run JB on the strategy's R series (`trade_series`): fat tails in R mean a
  few trades carry the result, so one lucky outlier can fake an edge. See [[Probability and Statistics for Trading]].
- **Mean and Sharpe.** Ratios built on the mean and standard deviation are fragile when one or two observations drive
  both.
- **Strong skew.** A strategy with many small wins and rare large losses (or the reverse) can look good for years. Look
  at the worst trade and the distribution, not only the average.

## Objective detection rule
`jarque_bera(r)` returns statistic, p value, `skew`, `excess_kurtosis`, a `normal` flag (p at least 0.05) and the
count. It needs at least 30 values. `profile(close)` runs it on log returns.
`trade_series(r)` runs it on a strategy's R series (needs 30 trades).

## Parameters
None besides the significance level (0.05).

## Variants and where schools disagree
- **Anderson-Darling, Shapiro-Wilk** are more powerful in small samples. JB uses only two moments, so it misses
  non-normality that shows in other features.
- **Hill estimator** and extreme-value theory estimate the tail exponent directly. Not built.
- Some trade on tails (selling or buying them). That is a different strategy family, see [[Implied Volatility Skew]].

## Pitfalls
- **Outliers from bad data.** A split not adjusted, a zero-price bar or a 100% jump is "kurtosis". Clean the data first.
  See the bar checks in [[Volatility Estimators]].
- **Pooled data.** Mixing stocks of different volatility (or one stock across a regime change) adds kurtosis that is
  not in either part. Test one stock at a time.
- **Autocorrelated data.** JB assumes independent observations. With clustering the p value is not exact. The rejection
  is still a fair signal because the conclusion (not normal) is rarely in doubt.
- **Lookahead.** Tail thresholds used in a rule must come from earlier data.

## Data required
Returns of at least 30 values (hundreds for stable skew and kurtosis, because both are noisy). Trade R for the Monte
Carlo check.

## In Edgewise
- Function: `jarque_bera` and `trade_series` in `src/edgewise/quant/diagnostics.py`; `profile` includes it.
- Quant tab, Tests section: JB with skew and excess kurtosis beside the p value (`/api/quant/diagnostics`). The Quant
  tab also has a returns distribution view (`/api/quant/distribution`).
- Stock analysis tab: time-series block (`research/stock.py`).
- Monte Carlo panel in the Tester: `backtest/montecarlo.py` returns an `independence` field built from `trade_series`.
  It includes this check on the trade R tails.
- strategy-lab and backtest-validator bots: wiring to be checked. As of 2026-11-27 no agent file mentions these
  functions.

Hub: [[Time-Series Tests for Trading]]. Related: [[Autocorrelation and Ljung-Box]], [[Stochastic Models]],
[[Volatility Estimators]], [[Probability and Statistics for Trading]].

## Sources (checked 2026-11-27)
- Jarque, C. M. and Bera, A. K. (1980). Efficient tests for normality, homoscedasticity and serial independence of
  regression residuals. *Economics Letters* 6(3), 255-259. https://ideas.repec.org/a/eee/ecolet/v6y1980i3p255-259.html
- statsmodels `jarque_bera`: https://www.statsmodels.org/stable/generated/statsmodels.stats.stattools.jarque_bera.html
- Edgewise code, `jarque_bera` docstring: "JB = T/6 (S^2 + (K-3)^2 / 4), chi-squared with 2 df".
