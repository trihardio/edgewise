---
type: concept
status: draft
family: Quant
aliases: ['Variance ratio', 'Lo-MacKinlay', 'VR test', 'Hurst exponent', 'Random walk test', 'Trend or reversion']
detector: edgewise.quant.diagnostics:variance_ratio, hurst, regime
tags: [concept, quant, statistics, trend, mean-reversion]
source: claude
updated: 2026-12-10
---
# Variance Ratio and Hurst

## Definition
If a price follows a random walk, the variance of a $q$-bar return is $q$ times the variance of a 1-bar return. The
**variance ratio** (Lo and MacKinlay, 1988) checks that.

$$VR(q) = \frac{\operatorname{Var}\big(r_t(q)\big)}{q\,\operatorname{Var}\big(r_t(1)\big)}\;\approx\;1 + 2\sum_{k=1}^{q-1}\left(1-\frac{k}{q}\right)\hat\rho_k$$

where $r_t(q)$ is the sum of $q$ consecutive 1-bar log returns and $\hat\rho_k$ is the autocorrelation at lag $k$
([[Autocorrelation and Ljung-Box]]). The right-hand form shows why it works: positive autocorrelation pushes $VR$
above 1, negative pushes it below.

| $VR(q)$ | Reading | Strategy family |
|---|---|---|
| $> 1$ | Moves persist over $q$ bars | Trend following, breakout |
| $= 1$ | Random walk | No linear edge in direction at this horizon |
| $< 1$ | Moves partly reverse over $q$ bars | Mean reversion, fade |

## The test statistic
Under a random walk, the heteroskedasticity-robust statistic is standard normal:

$$z^{*}(q) = \frac{VR(q)-1}{\sqrt{\hat\theta(q)}},\qquad \hat\theta(q)=\sum_{j=1}^{q-1}\left[\frac{2(q-j)}{q}\right]^{2}\hat\delta_j$$

$$\hat\delta_j=\frac{\sum_{t=j+1}^{T}(r_t-\bar r)^2(r_{t-j}-\bar r)^2}{\left[\sum_{t=1}^{T}(r_t-\bar r)^2\right]^2}$$

Use $z^*$, not the plain version. Returns change variance over time (volatility clustering, see
[[Stochastic Models]]), and the plain version then rejects a true random walk too often. $|z^*| > 1.96$ rejects at 5%.

Edgewise uses overlapping $q$-bar returns, which is the Lo-MacKinlay form and has more power than non-overlapping
blocks. Overlap is why the standard error has the $\hat\theta$ term. Do not run a plain t test on overlapping returns.

## Several horizons
One $q$ can mislead. The code tests $q = 2, 5, 10, 20$ bars (a $q$ is only used if the series has more than $4q$ values).
`regime()` calls the series **trending** or **mean-reverting** from the variance ratios that are significant at 5%
(the side with more significant ones wins), else **random walk**. Many horizons mean many tests. A single
borderline $z^*$ at one $q$ is weak evidence.

## Hurst exponent
The Hurst exponent $H$ describes how the spread of price changes grows with the horizon $\tau$:

$$\operatorname{std}\big(x_{t+\tau}-x_t\big)\;\propto\;\tau^{H}$$

Take logs, fit a line, and the slope is $H$.

| $H$ | Reading |
|---|---|
| 0.5 | Random walk |
| $> 0.5$ | Trending (persistent) |
| $< 0.5$ | Mean reverting (anti-persistent) |

It is the same idea as the variance ratio in another form: $VR(q) \approx q^{2H-1}$, so $H > 0.5$ goes with $VR > 1$.

**Estimation bias.** On short samples $H$ is biased and noisy. There is no reliable standard error from this method.
A reading of 0.55 on 300 bars is not evidence of a trend. Edgewise says so in the code: the estimate (the slope of
log standard deviation against log lag, 20 lags from 2 up to a quarter of the sample or 100) is biased on short samples.
Read it **beside** the variance ratio's $z^*$, never alone.
Two further cautions: a series with trends, level shifts or heavy tails can show $H$ far from 0.5 without any
persistent dependence, and different estimators (rescaled range, DFA, variance scaling) give different numbers for the
same data.

## Choosing a strategy family
1. Run the test on the asset at the horizon you will trade. Hourly bars and daily bars can disagree.
2. $VR$ above 1 with $z^*$ above 1.96 at several $q$: build trend or breakout rules.
3. $VR$ below 1 with $z^*$ below $-1.96$: build fade or mean-reversion rules, and check the half-life
   ([[Cointegration and Pairs]]) against your holding limit.
4. Near 1 and insignificant: the price is close to a random walk at that horizon. Look for an edge elsewhere
   (cross-section, volatility, a different horizon) rather than forcing a trend or reversion rule.
5. Keep markets apart: IDX, US, crypto and forex each get their own reading. Do not port a result across markets.
6. A rejection selects a *family*. It is not a strategy. Validate the actual rules with the usual gates.

## Objective detection rule
- `variance_ratio(logp, q)` returns VR, z* and p for one $q$. Input is log prices.
- `hurst(logp, max_lag=100)` returns the slope or None.
- `regime(profile)` returns trending / mean-reverting / random walk.
- `profile(close)` runs all of them on the last 1,500 closes (needs 120).
- DSL, rolling and causal (added 2026-12-10, `ta/library.py`): `hurst(x, n=250, max_lag=100)` is the same estimate as
  `hurst` above on the last n log prices (NaN with a price at or below zero), and `half_life(x, n=100)` is the bars a level
  `x` (a spread, `close - sma(close, 50)`, a z-score) needs to close half its gap to the mean, from `x[t] = a + b x[t-1]`:
  ln(0.5) / ln(b) when 0 < b < 1, NaN otherwise or past n/2 bars (same rule as `half_life` in `quant/diagnostics.py`).
  Bar-to-bar they are noisy; no filter built on them has been tested, so they are context until a backtest says more.

## Parameters
$q$ values (2, 5, 10, 20 by default), `max_lag` for Hurst, sample length.

## Variants and where schools disagree
- **Chow-Denning** joint test of several $q$ at once. It controls the false-positive rate over the whole set. Not built.
- **Non-overlapping** estimators lose data, Lo-MacKinlay overlapping ones are usual.
- **Rescaled range (R/S)** and **DFA** estimate $H$ differently. R/S is commonly reported as biased upward in short samples (not re-verified here).
- Some desks use Hurst as a live filter ("trade only when $H$ < 0.45"). Rolling Hurst is very noisy, so test the filter
  out of sample before trusting it.

## Pitfalls
- **Bid-ask bounce and stale prices** push $VR$ below 1 in illiquid stocks without any tradable reversion. See
  [[Autocorrelation and Ljung-Box]].
- **Trend in the mean.** A strong drift over the sample affects the estimates. Variance is taken around the sample mean
  in the formulas above.
- **Regime changes.** A stock that trended for two years and ranged for one averages to "random walk". Check
  sub-periods. See [[Time-Series Tests for Trading]].
- **Data snooping.** Scanning 800 stocks at four horizons gives thousands of tests. A few will reject by chance.
- **Lookahead.** Use returns up to the decision bar only.

## Data required
Log closes, at least a few hundred bars for $q$ up to 20. Edgewise needs 120 closes for the profile, but a reading on
120 bars is weak.

## In Edgewise
- Functions: `variance_ratio`, `hurst`, `regime` and `profile` in `src/edgewise/quant/diagnostics.py`.
- Quant tab, Tests section: variance ratios at each horizon, Hurst and the regime label (`/api/quant/diagnostics`).
- Stock analysis tab: time-series block (`research/stock.py`) reports whether the stock trends or reverts.
- Monte Carlo panel in the Tester: not used.
- strategy-lab and backtest-validator bots: wiring to be checked. As of 2026-11-27 no agent file mentions these
  functions. The intended use is to check a strategy's family against its market's regime.
- Measured on IDX: see [[2026-11-27 Time-series tests on IDX]].

Hub: [[Time-Series Tests for Trading]]. Related: [[Stationarity and Unit Roots]], [[Cointegration and Pairs]],
[[Mean Reversion Extremes]], [[Dow Theory]], [[Probability and Statistics for Trading]].

## Sources (checked 2026-11-27)
- Lo, A. W. and MacKinlay, A. C. (1988). Stock Market Prices do not Follow Random Walks: Evidence from a Simple
  Specification Test. *Review of Financial Studies* 1(1), 41-66.
  https://econpapers.repec.org/RePEc:oup:rfinst:v:1:y:1988:i:1:p:41-66
- Hurst, H. E. (1951). Long-term storage capacity of reservoirs. *Transactions of the American Society of Civil
  Engineers* 116, 770-799. (from memory: unverified)
- The relation $VR(q)\approx q^{2H-1}$ follows from the scaling definition above. It is a derivation, not a cited result.
- Edgewise code, `diagnostics.py`: `VR_LAGS = (2, 5, 10, 20)`, `hurst` docstring and shortcut comment.
