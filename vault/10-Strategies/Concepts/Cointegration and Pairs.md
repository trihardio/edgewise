---
type: concept
status: draft
family: Quant
aliases: ['Cointegration', 'Pairs trading', 'Engle-Granger', 'Johansen', 'Statistical arbitrage', 'Spread trading']
detector: edgewise.quant.diagnostics:engle_granger, johansen, half_life
tags: [concept, quant, statistics, mean-reversion, pairs]
source: claude
updated: 2026-11-27
---
# Cointegration and Pairs

## Definition
Two prices can each wander (unit root, see [[Stationarity and Unit Roots]]) and still be tied together: some mix of
them keeps returning to a level. That is **cointegration**. If $y_t$ and $x_t$ are each non-stationary but

$$s_t = y_t - \beta x_t$$

is stationary, then $y$ and $x$ are cointegrated and $s_t$ is the **spread**. A pairs trade buys the spread when it is
low and sells it when it is high, betting it comes back. Work on log prices.

Correlation is not cointegration. Two stocks can have returns correlated at 0.9 and a spread that drifts away for
years. Cointegration is about the levels, correlation is about the daily moves.

## Two tests

### Engle-Granger (one relation, two assets)
1. Regress $y$ on $x$ by OLS: $y_t = a + \beta x_t + u_t$.
2. Run an ADF test on the residual $\hat u_t$.
3. Reject the unit root = cointegrated.

Use **Engle-Granger critical values**, not the plain ADF table. The regression picks the $\beta$ that makes the
residual look most stationary, so the plain table is too optimistic.

The weakness: **the answer depends on which asset is on the left.** Regress $y$ on $x$ and you can pass, regress $x$ on
$y$ and you can fail. Asymptotically they agree, in a finite sample they do not. Edgewise reports both directions and
calls the pair cointegrated when the better one has p below 0.05. It also finds only one relation, so it cannot handle
a basket.

### Johansen (a basket, symmetric)
Johansen starts from the vector error-correction model (VECM) for $n$ series $Y_t$:

$$\Delta Y_t = \Pi\, Y_{t-1} + \sum_{i=1}^{k-1} \Gamma_i\, \Delta Y_{t-i} + \varepsilon_t,\qquad \Pi = \alpha \beta^{\top}$$

- $\beta$ holds the cointegrating vectors (the spreads). $\alpha$ is how fast each series pulls back.
- The **rank** of $\Pi$ is the number of independent cointegrating relations, from 0 to $n-1$. Rank 0 means nothing to
  trade.
- The rank is found from the eigenvalues $\hat\lambda_1 > \dots > \hat\lambda_n$ of a canonical-correlation problem.

**Trace statistic** ($H_0$: rank is at most $r$):

$$\lambda_{trace}(r) = -T \sum_{i=r+1}^{n} \ln(1-\hat\lambda_i)$$

**Max-eigenvalue statistic** ($H_0$: rank is $r$, $H_1$: rank is $r+1$):

$$\lambda_{max}(r) = -T \ln(1-\hat\lambda_{r+1})$$

Test $r=0$ first. If the statistic is above its critical value, move to $r=1$, and stop at the first failure. The
critical values are not chi-squared: they come from simulation tables (Osterwald-Lenum, as used by statsmodels).

Why use it: it treats all series alike (no "left-hand side" choice), it finds several relations in a basket of 3 or
more, and it gives the weights $\beta$ directly.

Costs: it needs a lot of data (Edgewise refuses under 250 common bars), and the rank is **sensitive to the number of
lagged differences $k-1$ and to the deterministic terms**. Edgewise reports the rank for lags 1 to 3 so you can see
when the answer flips. Rank flipping with lag length means the relation is fragile. Do not trade it.

| | Engle-Granger | Johansen |
|---|---|---|
| Relations found | One | Up to $n-1$ |
| Depends on which asset is regressed | Yes | No |
| Assets | 2 (3+ is awkward) | 2 to many |
| Data needed | Moderate | Large |
| Sensitive to lag choice | Little | Yes |
| Output | Hedge ratio, residual ADF | Rank, weights, both statistics |

## Trading the spread
1. **Half-life.** Fit $s_{t+1} = a + b\,s_t + e$. Then the half-life is $\ln(0.5)/\ln(b)$ bars, valid for $0<b<1$.
   Compare it with your holding limit. A half-life of 60 sessions is no use for an intraday plan. Edgewise returns
   nothing when $b$ is outside $(0,1)$, or when the half-life is more than half the history (that is drift, not a pull).
2. **Z-score.** $z_t = (s_t - \bar s)/\sigma_s$. A common starting rule: enter at $|z| \ge 2$, exit at $z \approx 0$,
   stop at $|z| \ge 3$ or after about two half-lives. These are starting values to test, not measured edges.
3. **Estimate on past data only.** $\beta$, the mean and $\sigma_s$ come from the window before the decision bar. A
   hedge ratio fitted on the whole sample is lookahead.
4. **Costs and borrow.** Two legs pay two spreads and two fees. A short leg may cost borrow.

## IDX caveat: the short leg is not available
A retail account cannot short IDX stocks, so Rassam's IDX trading is long-only (see [[Market Breadth]]).
A classic long-short pair is therefore not tradable on IDX. What remains:

- **Long-only variant.** Buy only the cheap leg when the spread is low, sell it when the spread returns. You carry the
  market risk of that stock, so it is a mean-reversion trade with a relative-value filter, not a hedged trade.
- **Spread as a filter.** Use the z-score to rank which stock in a cointegrated group to buy.
- **Other markets.** Crypto perpetuals and forex allow both legs. Check funding on the perp leg and fees on both.

Cointegration on IDX can still be measured and reported. Tradability is a separate question.

## Objective detection rule
- Pair: `engle_granger(y, x)` with at least 100 common bars, both directions. Cointegrated when the lower p is below 0.05.
- Basket: `johansen(df)` with 2 to 12 columns, at least 250 common bars, `rank` from the 95% trace test. Weights come
  from the first eigenvector, normalised on the first asset.
- Then `half_life(spread)` and the current z-score.

## Parameters
`lags` (Johansen, default 1, and 1 to 3 reported), `det_order` (0 = constant), window length, entry and exit z.

## Variants and where schools disagree
- **Kalman filter** hedge ratio that updates every bar, instead of a fixed $\beta$. More adaptive, more to overfit.
- **Distance method**: match stocks by the smallest sum of squared normalised price gaps. No statistical test, easy to
  explain, weaker.
- **Sector logic first.** Many desks pick pairs from the same industry and only then test. This cuts the number of
  tests and so the false positives.

## Pitfalls
- **Data snooping.** Scan 500 stocks pairwise (about 125,000 pairs) and thousands will "pass" at 5% by chance. Pick
  pairs with an economic reason first, correct for the number of tests, and confirm on later data. See
  [[Time-Series Tests for Trading]].
- **A relation that was real and broke.** Mergers, a change of control, a rights issue or a change in the business
  break the tie. Re-test on a rolling window and stop trading when the test fails.
- **Stale or illiquid prices.** Thin IDX stocks have days with no trade. A spread built on stale closes reverts
  because of the stale price, not the market.
- **Corporate actions.** Use adjusted prices on both legs.
- **Lookahead** in the hedge ratio, as above.

## Data required
Adjusted daily or intraday closes of every leg on a shared calendar, at least 100 bars (pair) or 250 bars (basket), and
more is better.

## In Edgewise
- Functions: `engle_granger`, `johansen` and `half_life` in `src/edgewise/quant/diagnostics.py`. The continuous-time
  fit `fit_ou` in `src/edgewise/quant/stochastic.py` is described in [[Stochastic Models]].
- Quant tab, Tests section: Johansen on a basket of symbols (`/api/quant/coint`). Default basket in the UI is four
  IDX banks.
- Stock analysis tab: not wired for cointegration (it uses the single-stock profile).
- Monte Carlo panel in the Tester: not used.
- strategy-lab and backtest-validator bots: wiring to be checked. As of 2026-11-27 no agent file mentions these
  functions. A pairs strategy YAML does not exist yet, and the DSL has no spread function. Both are not built.
- Measured on IDX: see [[2026-11-27 Time-series tests on IDX]].

Hub: [[Time-Series Tests for Trading]]. Related: [[Stationarity and Unit Roots]], [[Variance Ratio and Hurst]],
[[Mean Reversion Extremes]], [[Cross-Sectional Momentum]], [[Probability and Statistics for Trading]].

## Sources (checked 2026-11-27)
- Engle, R. F. and Granger, C. W. J. (1987). Co-integration and Error Correction: Representation, Estimation, and
  Testing. *Econometrica* 55(2), 251-276. https://econpapers.repec.org/RePEc:ecm:emetrp:v:55:y:1987:i:2:p:251-76
- Johansen, S. (1991). Estimation and Hypothesis Testing of Cointegration Vectors in Gaussian Vector Autoregressive
  Models. *Econometrica* 59(6), 1551-1580.
  https://econpapers.repec.org/RePEc:ecm:emetrp:v:59:y:1991:i:6:p:1551-80
- statsmodels `coint` (null = no cointegration, MacKinnon critical values):
  https://www.statsmodels.org/stable/generated/statsmodels.tsa.stattools.coint.html
- statsmodels `coint_johansen` (trace and max-eigenvalue statistics, `k_ar_diff`, `det_order`):
  https://www.statsmodels.org/stable/generated/statsmodels.tsa.vector_ar.vecm.coint_johansen.html
- IDX short selling for retail: taken from the long-only statement in [[Market Breadth]] and the brief from Rassam.
  Not re-verified against an IDX or OJK source (unverified).
