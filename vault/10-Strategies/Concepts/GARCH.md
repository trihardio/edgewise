---
type: concept
status: draft
family: Quant
aliases: ['GARCH(1,1)', 'GJR-GARCH', 'GJR', 'Volatility clustering', 'Leverage effect', 'News impact curve', 'Persistence']
detector: edgewise.quant.garch (fit, filtered, term_structure, news_impact, var_test, walk_forward, score)
tags: [concept, quant, volatility, garch]
source: claude
updated: 2026-12-05
---
# GARCH

## Definition
Volatility clusters: big moves follow big moves, calm follows calm, while the direction stays close to a coin flip.
GARCH (Bollerslev 1986) writes the variance of the next return as a mix of a constant, the last surprise and the last
variance. It forecasts **how much** price moves, never **which way**. Lemma's Quant, Models, GARCH page fits it and
measures it. The older one-liner fit in [[Stochastic Models]] (`stochastic.fit_garch`, variance targeting, normal shocks)
stays; `quant/garch.py` reuses its `garch_forecast` and adds what that fit lacks (a mean, a leverage term, fat tails,
standard errors, AIC and BIC, VaR tests, a walk-forward score).

## Objective detection rule
Returns r = 100 x log return, e = r - mu, shock z = e / sqrt(h) with unit variance (normal, or Student-t scaled to unit variance).

```
h[t+1] = omega + (alpha + gamma * 1[e[t] < 0]) * e[t]^2 + beta * h[t]        gamma = 0: GARCH(1,1);  gamma > 0: GJR
persistence  p = alpha + beta + gamma / 2          long-run variance = omega / (1 - p)      half-life = ln 0.5 / ln p
E[h[t+k]] = LR + p^(k-1) (h[t+1] - LR)             average over the next n bars: stochastic.garch_forecast
news impact: h[t+1] as a function of e[t], h[t] held at the sample variance (GARCH: a symmetric bowl; GJR: steeper for falls)
```
- Fit: maximum likelihood (SciPy SLSQP) on returns scaled to unit variance, constraints omega > 0, alpha >= 0, beta >= 0,
  alpha + gamma >= 0, p <= 0.9999. Pre-sample h and e^2 = the 0.94-weighted mean of the first 75 e^2 (as the `arch` package does).
- Standard errors: inverse of the central-difference Hessian of -loglik (classical, not the robust sandwich); none where a
  parameter sits on a limit. AIC = 2k - 2LL, BIC = k ln n - 2LL.
- Diagnostics on z: Ljung-Box on z and z^2 (df drops by the alpha, beta, gamma count for z^2; [[Autocorrelation and Ljung-Box]]),
  Jarque-Bera ([[Fat Tails and Jarque-Bera]]), QQ against the fitted shock.
- VaR (1 day): mu + sqrt(h) q(1 - level). Kupiec (right number of breaches), Christoffersen independence and conditional coverage
  (breaches not in runs); see [[Value at Risk and Expected Shortfall]].
- Walk-forward: first fit on the first 60% of the bars, then refit every 63 bars on all earlier bars (expanding window, warm start).
  The forecast for bar t uses returns to t - 1 and the latest refit only. Compared with EWMA (lambda 0.94, zero mean, RiskMetrics) and the
  sample variance of the last 21 returns, by QLIKE = ln f + y / f (lower is better) and MSE, against two proxies for realised
  variance y: the squared return and the Parkinson range ([[Volatility Estimators]]; flat bars are missing, not zero; it skips the
  overnight gap, so it reads low for stocks). Diebold-Mariano p-values with a Newey-West variance.
- Annualise: x sqrt(252) for stocks, forex, commodities; x sqrt(365) for crypto (trades every day).

## Parameters
| Name | Default | Notes |
|---|---|---|
| model | GARCH, GJR x normal, t | four fits per asset; the page marks the lowest BIC |
| split | 0.6 | in sample = first 60%, out of sample = last 40% |
| refit step | 63 bars | about a quarter |
| EWMA lambda | 0.94 | RiskMetrics |
| window | 21 bars | rolling sample variance |
| burn | 100 bars | skipped when scoring (start-up of the baselines) |
| near unit root | p > 0.995 | long-run level and half-life are shown as not meaningful |

## Variants and where schools disagree
- **GJR vs EGARCH vs news-impact asymmetries**: GJR is implemented; EGARCH, FIGARCH, GARCH-in-mean and realised GARCH are not.
- **Normal vs Student-t**: variance forecasts barely change (the normal likelihood is a quasi-likelihood that still estimates the
  variance dynamics); the t changes the tails, so VaR, and it pulls persistence up (see Pitfalls).
- **Robust vs classical standard errors**: classical here (the task named the numerical Hessian); `arch` defaults to robust.

## Pitfalls
- **Near unit root.** With fat tails the likelihood pushes alpha + beta to the limit: Bitcoin and Ethereum with t shocks reach 0.9999,
  gold and EUR/USD 0.998, BBCA 0.997. The long-run variance omega / (1 - p) then explodes (Bitcoin GARCH-t: 712% a year) and the term
  structure drifts up to it. The `arch` package gives the same parameters, so it is the data (regime shifts), not the optimiser. The page
  shows "no stable level" and treats only the first weeks of the term structure as informative.
- **Squared-return proxy is noisy**; QLIKE is robust to that noise, MSE is not (a few days dominate it). Parkinson is less noisy but biased low
  for stocks with overnight gaps.
- **Picking the best of four variants after seeing the out-of-sample score flatters its p-value.** The page shows every variant's p.
- **Parameters move.** One fit for 20 years averages regimes; the walk-forward refit is the honest version.
- **IDX stocks**: 11-12% of days have an unchanged close (tick size, thin trade): zero returns are kept.
- **Gold** is the front-month future (rolls); **EUR/USD** before 2010 has wrong bars on Yahoo (whole bars near 1.49-1.50 on 2008-10-08 and 2008-12-08).
- An outlier rule "drop a >8% day reversed next day" would have removed IHSG's real -8.0% / +7.6% days of 22-23 January 2008, so none is used.
- Lookahead: the in-sample "conditional volatility" line uses full-sample parameters. It describes the model; only the walk-forward is a test.

## Data required
Daily closes (high and low for the range proxy). Free: Yahoo Finance (IDX, US, forex, futures), Binance (crypto); LSE Data when `LSE_API_KEY` is set
(`edgewise.data.lse.bars`). At least 500 returns plus 250 for the test. The bar of today is dropped while it forms.

## Measured (2026-12-05)
Read [[2026-12-05 GARCH forecasts, measured]] for the table. Short version: against the squared-return proxy the best GARCH variant beat
EWMA and the 21-day window out of sample on IDX stocks and the S&P 500 (p 0.005 to 0.02 against EWMA), but not distinguishably on Bitcoin,
Ethereum, gold or EUR/USD (p 0.08 to 0.53 against EWMA); against the range proxy only the S&P 500 was a clear win; IHSG, TLKM, Bitcoin and Ethereum tied EWMA; BBCA, BBRI, gold and EUR/USD were slightly worse (gold significantly).
No trading edge is claimed: a better variance forecast is a sizing input, not a signal.

## Used by
- Quant page, Models tab, GARCH (`ui/src/quant/lab/Garch.tsx`, route `/api/lab/garch`)
- bot tool `quant.garch` (`edgewise.quant.garch:forecast`)
- [[Stochastic Models]], [[Volatility Estimators]], [[Value at Risk and Expected Shortfall]], [[Volatility Targeting and Managed Portfolios]], [[Range Forecast]]
