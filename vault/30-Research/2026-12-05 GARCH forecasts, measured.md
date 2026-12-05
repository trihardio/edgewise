---
type: research
date: 2026-12-05
markets: [idx, us, crypto, forex, commodity]
status: done
tags: [research, volatility, garch, quant]
---

# GARCH forecasts, measured (2026-12-05)

Rassam asked to "fully understand and implement the GARCH model". The Quant, Models, GARCH page teaches it (equation, what each
number means, news impact, residual tests) and measures it. Concept note: [[GARCH]]. Code: `src/edgewise/quant/garch.py`,
route `src/edgewise/api/lab_garch.py`, page `ui/src/quant/lab/Garch.tsx`, tests `tests/test_garch.py`.

**Question:** does a GARCH variance forecast beat EWMA (lambda 0.94) and the 21-day window out of sample, on IHSG, BBCA, Bitcoin and the S&P 500
(and five more assets)? **Short answer:** on IDX stocks and the S&P 500 a little, measurably, against a squared-return proxy; on Bitcoin,
Ethereum, gold and EUR/USD it is not distinguishable from EWMA; the best variant beats the 21-day window on all nine. Against the range proxy
it ties EWMA on four, is slightly worse on four, and is a clear win only on the S&P 500. This is variance, not direction: no trading edge is claimed.

## Method
- Data: closed daily bars (today's bar dropped while it forms), Yahoo Finance for IDX, US, forex, futures; Binance for crypto (no `LSE_API_KEY`
  was set, so LSE Data was not used). 2005-01-03 to 2026-12-04, except Bitcoin and Ethereum from 2017-08-17 and EUR/USD from 2010-01-01. IHSG = `IDX:COMPOSITE`
  (^JKSE), S&P 500 = ^GSPC (cash index), gold = `COMEX:GC1!` (front-month future, rolls), EUR/USD = `FX:EURUSD`. Returns are 100 x log returns.
- Models: GARCH(1,1) and GJR-GARCH(1,1), each with normal and with Student-t shocks, constant mean, maximum likelihood.
- In sample: first 60% of the days. Out of sample: the last 40%, refitted every 63 days on all earlier days (expanding window), each day forecast
  from returns up to the day before and the latest refit. EWMA and the window have nothing to fit.
- Scores: QLIKE = ln f + y/f (lower is better) against two proxies for the day's variance y: the squared return, and the Parkinson range.
  Diebold-Mariano p-value of the QLIKE gap (Newey-West variance). Annualised with 252 days (stocks, forex, commodities), 365 (crypto).
- The "best GARCH variant" is the one with the lowest out-of-sample QLIKE of the four, picked after seeing it: its p-value flatters it a little.
  The page lists all four with their own p-values.

## Checks that the maths is right
- Variance recursion equals a hand computation (including the leverage term and the pre-sample value) and `stochastic.garch_var` when gamma = 0.
- Log-likelihood equals a direct sum of `scipy.stats` log-densities, normal and t.
- Parameter recovery on simulated paths, true values omega 0.05, alpha 0.08, beta 0.90 (GARCH, 40 paths of 3,000 days):
  mean alpha 0.082, beta 0.899, omega 0.049; spread of the estimates 0.0107, 0.0138, 0.0113 against mean standard error 0.0109, 0.0135, 0.0136;
  95% intervals covered the truth 97.5%, 92.5%, 95% of the time. GJR with t shocks (5,000 days, 3 paths; true gamma 0.10, nu 6):
  gamma 0.095, 0.126, 0.104; nu 6.5, 6.2, 6.4. Tests use tolerances of about 3 standard errors on fixed seeds.
- No lookahead, proven: rewriting every return from bar 1,000 on (inside a refit block) leaves every forecast before bar 1,000 bit-for-bit identical.
  A deliberately leaky variant (fit on the whole block) fails the same assertion.
- Cross-check against the reference `arch` package (9.0.0, throwaway virtualenv, `cov_type="classic"`, constant mean, no rescaling), same series
  (IHSG 5,309 returns, Bitcoin 3,396, to 2026-12-04), all four fits:

| Series, fit | log-lik (mine - arch) | largest parameter difference | largest standard-error difference |
|---|---|---|---|
| IHSG GARCH-n | -0.0074 | 4.2e-5 | 3e-5 or less |
| IHSG GJR-n | -0.0007 | 7.9e-5 | 3e-5 or less |
| IHSG GARCH-t | -0.0191 | 2.3e-4 (nu) | 3e-5 or less |
| IHSG GJR-t | -0.0178 | 3.0e-4 (nu) | 3e-5 or less |
| BTC GARCH-n | -0.0005 | 4.2e-5 | 1.0e-5 |
| BTC GJR-n | +0.0001 | 2.3e-5 | 1.0e-5 |
| BTC GARCH-t | -0.0263 | 1.7e-3 (nu) | 9e-5 |
| BTC GJR-t | -0.0254 | 1.6e-3 (nu) | 1.1e-4 |

  Mine stops a hair short of arch's optimum on the t fits (0.03 log-likelihood units of 8,400); everything else agrees to four or more digits.

## Out of sample, squared-return proxy (mean QLIKE, lower is better)
| Asset | OOS days | BIC-best fit | EWMA | 21-day | best GARCH variant | vs EWMA | p | vs 21-day | p |
|---|---|---|---|---|---|---|---|---|---|
| IHSG | 2124 | GJR-t | 1.030 | 1.095 | 0.957 (GJR-n) | -0.074 | 0.008 | -0.138 | <0.001 |
| BBCA | 2116 | GJR-t | 1.906 | 1.993 | 1.857 (GJR-n) | -0.049 | 0.005 | -0.137 | <0.001 |
| BBRI | 2117 | GJR-t | 2.329 | 2.411 | 2.287 (GJR-n) | -0.042 | 0.019 | -0.124 | <0.001 |
| TLKM | 2117 | GARCH-t | 2.372 | 2.462 | 2.331 (GJR-n) | -0.041 | 0.016 | -0.131 | <0.001 |
| BTC | 1359 | GARCH-t | 2.767 | 2.868 | 2.745 (GJR-t) | -0.022 | 0.501 | -0.123 | 0.044 |
| ETH | 1359 | GARCH-t | 3.434 | 3.614 | 3.397 (GJR-n) | -0.037 | 0.526 | -0.217 | 0.069 |
| SPX | 2206 | GJR-t | 1.004 | 1.058 | 0.906 (GJR-n) | -0.098 | 0.012 | -0.152 | <0.001 |
| GOLD | 2205 | GJR-t | 1.083 | 1.154 | 1.061 (GJR-t) | -0.022 | 0.076 | -0.094 | <0.001 |
| EURUSD | 1762 | GARCH-t | -0.617 | -0.569 | -0.627 (GARCH-n) | -0.010 | 0.383 | -0.059 | 0.008 |

Reading: on IHSG, BBCA, BBRI, TLKM and the S&P 500 the leverage variant (GJR) beats EWMA by 0.04 to 0.10 QLIKE (p 0.005 to 0.02). On Bitcoin,
Ethereum, gold and EUR/USD the gap is 0.01 to 0.04 and p is 0.08 to 0.53: GARCH barely beats EWMA there. The best variant beats the 21-day window on all nine (p 0.044 on Bitcoin, 0.069 on Ethereum, 0.008 on EUR/USD,
below 0.001 elsewhere), which is the easy comparison.

## Out of sample, range proxy (Parkinson)
| Asset | OOS days | BIC-best fit | EWMA | 21-day | best GARCH variant | vs EWMA | p | vs 21-day | p |
|---|---|---|---|---|---|---|---|---|---|
| IHSG | 2124 | GJR-t | 0.651 | 0.680 | 0.650 (GARCH-n) | -0.001 | 0.902 | -0.030 | 0.020 |
| BBCA | 2116 | GJR-t | 1.552 | 1.597 | 1.570 (GJR-n) | +0.018 | 0.068 | -0.026 | 0.104 |
| BBRI | 2117 | GJR-t | 1.949 | 1.985 | 1.966 (GJR-t) | +0.017 | 0.058 | -0.019 | 0.314 |
| TLKM | 2117 | GARCH-t | 2.023 | 2.063 | 2.018 (GJR-n) | -0.006 | 0.537 | -0.045 | <0.001 |
| BTC | 1359 | GARCH-t | 2.865 | 2.967 | 2.818 (GARCH-t) | -0.047 | 0.141 | -0.149 | 0.010 |
| ETH | 1359 | GARCH-t | 3.479 | 3.665 | 3.433 (GJR-n) | -0.046 | 0.333 | -0.231 | 0.056 |
| SPX | 2206 | GJR-t | 0.537 | 0.534 | 0.448 (GJR-n) | -0.088 | <0.001 | -0.086 | <0.001 |
| GOLD | 2205 | GJR-t | 0.920 | 0.978 | 0.939 (GJR-n) | +0.019 | 0.003 | -0.040 | 0.008 |
| EURUSD | 1762 | GARCH-t | -0.841 | -0.812 | -0.828 (GARCH-t) | +0.013 | 0.089 | -0.017 | 0.259 |

Reading: with the less noisy proxy the picture changes. IHSG, TLKM, Bitcoin and Ethereum are ties with EWMA (p 0.14 to 0.90);
BBCA, BBRI, gold and EUR/USD are slightly worse than EWMA (+0.013 to +0.019; only gold is significant, p 0.003); only the S&P 500 is a clear win
(p below 0.001). Against the 21-day window the best variant wins with p below 0.05 on five of nine (IHSG, TLKM, Bitcoin, S&P 500, gold), not on BBCA, BBRI, EUR/USD.
Parkinson ignores the overnight gap, so it reads low for IDX and US stocks: the proxy, not only the model, differs between the two tables.

## In sample (the same days the first fit used), squared-return proxy
| Asset | EWMA | 21-day | best GARCH variant (in sample) |
|---|---|---|---|
| IHSG | 1.261 | 1.322 | 1.216 (GJR-n) |
| BBCA | 2.218 | 2.303 | 2.188 (GJR-n) |
| BBRI | 2.667 | 2.734 | 2.628 (GJR-n) |
| TLKM | 2.291 | 2.383 | 2.246 (GJR-n) |
| BTC | 3.817 | 4.069 | 3.688 (GJR-n) |
| ETH | 4.244 | 4.372 | 4.197 (GJR-n) |
| SPX | 0.814 | 0.879 | 0.728 (GJR-n) |
| GOLD | 1.225 | 1.275 | 1.204 (GJR-n) |
| EURUSD | -0.294 | -0.253 | -0.322 (GJR-n) |

The best GARCH variant is ahead of EWMA and the window in sample on all nine assets. The in-sample gap against EWMA is larger than the out-of-sample one on Bitcoin (0.13 against 0.02)
and EUR/USD (0.03 against 0.01): the in-sample number is the fit, not the forecast.

## Value at Risk, out of sample (the model with the lowest BIC)
| Asset | BIC-best fit | persistence | 95%: breaches / expected | Kupiec p | Christoffersen p | 99%: breaches / expected | Kupiec p | Christoffersen p |
|---|---|---|---|---|---|---|---|---|
| IHSG | GJR-t | 0.9721 | 122 / 106 | 0.124 | 0.101 | 28 / 21 | 0.160 | 0.256 |
| BBCA | GJR-t | 0.9967 | 103 / 106 | 0.779 | 0.851 | 14 / 21 | 0.096 | 0.227 |
| BBRI | GJR-t | 0.9931 | 84 / 106 | 0.024 | 0.073 | 18 / 21 | 0.477 | 0.266 |
| TLKM | GARCH-t | 0.9605 | 103 / 106 | 0.775 | 0.960 | 20 / 21 | 0.796 | 0.398 |
| BTC | GARCH-t | 0.9999 | 72 / 68 | 0.617 | 0.042 | 8 / 14 | 0.099 | 0.024 |
| ETH | GARCH-t | 0.9999 | 58 / 68 | 0.204 | 0.055 | 10 / 14 | 0.304 | 0.552 |
| SPX | GJR-t | 0.9807 | 142 / 110 | 0.003 | 0.011 | 36 / 22 | 0.006 | 0.013 |
| GOLD | GJR-t | 0.9980 | 130 / 110 | 0.060 | 0.095 | 26 / 22 | 0.411 | 0.523 |
| EURUSD | GARCH-t | 0.9975 | 86 / 88 | 0.818 | 0.791 | 16 / 18 | 0.694 | 0.799 |

Reading: the lowest-BIC fit is a Student-t model on every asset. At 99% the VaR line held (Kupiec p 0.096 to 0.80) on every asset except the S&P 500; BBCA (14 of 21) and
Bitcoin (8 of 14) breach less often than promised (the line is wide, p about 0.1). The S&P 500 is the failure: 36 breaches against 22 expected at 99%, 142 against 110 at 95%
(Kupiec p 0.006 and 0.003), the line is too tight. BBRI at 95% is too wide (84 against 106, Kupiec p 0.024). Bitcoin's breaches come in runs
(Christoffersen p 0.042 at 95%, 0.024 at 99%).

## What this means for Lemma
- Use GARCH as a **sizing and risk input** for IDX and US index names: a slightly better one-day variance than EWMA, with leverage. Do not read it as a signal.
- For crypto, gold and forex the simpler EWMA is as good: GARCH adds a near-unit-root fit whose long-run level is meaningless (Bitcoin GARCH-t: persistence 0.9999,
  long-run vol 712%).
- The page flags a persistence above 0.995 and drops the long-run level and half-life from the tiles.
- The nowcast tile updates tomorrow's variance with the running return when ticks flow (omega + (alpha + gamma 1[e<0]) e^2 + beta h): tested against the recursion.

## Not verified
- LSE Data bars: no key set, so only the Yahoo and Binance path ran. `edgewise.data.lse.bars` is called when the module exists; its output was not exercised here.
- The live nowcast was tested on its logic (market hours, stale ticks, impossible prices, the update formula) with simulated ticks, not on a running stream.
- The page was type-checked and server-rendered with real payloads; no browser check (the coordinator does it after wiring).
- Standard errors are classical (inverse Hessian); the robust sandwich was not built. Bad-tick checks beyond the EUR/USD 2008 bars were not made on IDX stocks.
- Public holidays are not in the market-open test for the live label (hours and weekends only).
