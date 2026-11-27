---
type: concept
status: draft
family: Quant
aliases: ['ADF', 'Augmented Dickey-Fuller', 'Unit root', 'Stationarity', 'KPSS', 'Spurious regression']
detector: edgewise.quant.diagnostics:adf (also used inside engle_granger)
tags: [concept, quant, statistics, mean-reversion]
source: claude
updated: 2026-11-27
---
# Stationarity and Unit Roots

## Definition
A series is **stationary** when its mean, variance and autocorrelation do not change over time. A stationary series
keeps coming back to a level. A series with a **unit root** does not: a shock stays in it for good, like a random walk.
Prices are close to unit-root series. Returns, and a good spread between two assets, are stationary.

Why a trader cares: a mean-reversion strategy needs an anchor to revert to. If the series has a unit root, there is no
anchor and "cheap versus its average" means nothing. The **Augmented Dickey-Fuller (ADF) test** asks the question.

$$\Delta y_t = \alpha + \beta t + \gamma\, y_{t-1} + \sum_{i=1}^{p} \delta_i\, \Delta y_{t-i} + \varepsilon_t$$

- $H_0$: $\gamma = 0$. The series has a unit root (it wanders).
- $H_1$: $\gamma < 0$. The series is stationary (it reverts).
- Test statistic: $t = \hat\gamma / SE(\hat\gamma)$. It is compared with **Dickey-Fuller critical values, not normal ones**.
  More negative than the critical value = reject the unit root.
- The lagged differences $\Delta y_{t-i}$ soak up autocorrelation so that $\varepsilon_t$ is close to white noise. Pick
  $p$ by AIC or BIC.
- The $\beta t$ term is optional. Use constant only (`c`) for a spread, constant plus trend (`ct`) for a price that drifts.

## Objective detection rule
`adf(series)` returns the statistic, p value, lags used, the 5% critical value and `unit_root = True` when p is 0.05 or
more. Read it as follows.

| Result | Reading | Trading use |
|---|---|---|
| p < 0.05 | Unit root rejected, the series reverts | A spread or ratio may be traded against its mean |
| p >= 0.05 | Unit root NOT rejected | Do not trade the level against its mean. This is not proof of a random walk. |

## Run it before you trade a spread
Test the **spread** (or ratio, or residual), never each leg alone. Both legs having a unit root is the normal case and
is the starting point of [[Cointegration and Pairs]]. The question is whether the combination does not.

Three traps:

1. **Estimated spreads need different critical values.** If the spread is the residual of a regression (for example
   BBRI regressed on BBNI), ordinary least squares has already chosen the coefficients that make the residual look as
   stationary as possible. The plain ADF table is then too optimistic and rejects too often. Use the
   Engle-Granger critical values (MacKinnon). The function `engle_granger` does this.
2. **Low power.** On a short sample ADF often fails to reject a unit root even when the series really reverts slowly.
   Not rejecting on 200 bars proves little. Rejecting is the informative outcome.
3. **Structural breaks.** A regime change (a policy shift, a delisting-risk event, a trading halt) can make a
   stationary series look like it has a unit root. Test sub-periods too.

## Spurious regression
Regress one random walk on another, independent random walk and you will often get a high $R^2$ and a "significant"
slope. The residual is itself a random walk. This is the **spurious regression** problem (Granger and Newbold, 1974).
Two defences: work with returns (differences), or check that the residual is stationary, which is exactly what
cointegration testing does. A backtest that regresses price on price without that check can show a "hedge ratio" that
is noise.

## KPSS: the test from the other side
KPSS (Kwiatkowski, Phillips, Schmidt, Shin, 1992) flips the hypotheses: $H_0$ is **stationary**, $H_1$ is a unit root.
Use both:

| ADF | KPSS | Reading |
|---|---|---|
| rejects | does not reject | Stationary |
| does not reject | rejects | Unit root |
| rejects | rejects | Conflict: often a break or a long-memory series, look closer |
| neither | neither | Not enough data to say |

Edgewise does not run KPSS yet (not built). `statsmodels.tsa.stattools.kpss` is the reference implementation.

## Parameters
- `regression`: `c` (default), `ct`, `n` or `ctt`.
- Lag selection: AIC, set inside `adf`. The maximum lag is the statsmodels default.
- Minimum length: 50 values. Fewer raises an error.

## Variants and where schools disagree
- Phillips-Perron fixes serial correlation with a non-parametric correction instead of lagged differences.
- Elliott-Rothenberg-Stock (DF-GLS) has more power than ADF when a trend is present.
- Some desks skip unit-root tests and go straight to the half-life of the spread ([[Cointegration and Pairs]]). It
  answers "how fast" but not "is there reversion at all".

## Pitfalls
- **Prices versus returns.** ADF on a price series nearly always says unit root, and ADF on returns nearly always says
  stationary. Neither tells you anything new. The useful application is a spread.
- **Many tests, one p value.** Testing 200 pairs and keeping the ones with p < 0.05 gives about 10 false pairs by
  chance. See [[Time-Series Tests for Trading]] for the multiple-testing rule.
- **Overlapping samples.** Do not test a series built from overlapping windows. The errors are autocorrelated by
  construction.
- **Lookahead.** Estimate the hedge ratio and run ADF on data before the decision date only.

## Data required
Log closes (or a spread of log closes) of at least 50 values, in practice 250 or more. Daily or intraday bars.

## In Edgewise
- Function: `adf` in `src/edgewise/quant/diagnostics.py`. `engle_granger` calls the Engle-Granger version.
  KPSS: not built.
- Quant tab, Tests section: ADF on the chosen asset (`/api/quant/diagnostics`).
- Stock analysis tab: time-series block from `research/stock.py`, built on `diagnostics.profile`.
- Monte Carlo panel in the Tester: does not use ADF. It uses [[Autocorrelation and Ljung-Box]] and [[Fat Tails and Jarque-Bera]].
- strategy-lab and backtest-validator bots: wiring to be checked. As of 2026-11-27 no agent file in `agents/` mentions
  these functions.
- Measured on IDX: see [[2026-11-27 Time-series tests on IDX]].

Hub: [[Time-Series Tests for Trading]]. Related: [[Cointegration and Pairs]], [[Variance Ratio and Hurst]],
[[Stochastic Models]] (the Ornstein-Uhlenbeck fit `fit_ou` in `quant/stochastic.py` is the continuous-time form of the
same reversion), [[Probability and Statistics for Trading]].

## Sources (checked 2026-11-27)
- Dickey, D. A. and Fuller, W. A. (1979). Distribution of the Estimators for Autoregressive Time Series with a Unit
  Root. *Journal of the American Statistical Association* 74(366), 427-431.
- Granger, C. W. J. and Newbold, P. (1974). Spurious regressions in econometrics. *Journal of Econometrics* 2(2),
  111-120. https://ideas.repec.org/a/eee/econom/v2y1974i2p111-120.html
- Kwiatkowski, D., Phillips, P., Schmidt, P., Shin, Y. (1992). Testing the null hypothesis of stationarity against the
  alternative of a unit root. *Journal of Econometrics* 54(1-3), 159-178.
  https://ideas.repec.org/a/eee/econom/v54y1992i1-3p159-178.html
- statsmodels `adfuller` (regression options, AIC lag choice, MacKinnon p values):
  https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.adfuller.html
- statsmodels `coint` (Engle-Granger test, MacKinnon 1994 and 2010 critical values):
  https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.coint.html
- statsmodels `kpss`: https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.kpss.html
