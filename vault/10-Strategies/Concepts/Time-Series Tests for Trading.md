---
type: concept
status: draft
family: Quant
aliases: ['Time-series diagnostics', 'Quant tests', 'Statistical tests for trading', 'Diagnostics hub']
detector: edgewise.quant.diagnostics (adf, ljung_box, jarque_bera, variance_ratio, hurst, half_life, profile, engle_granger, johansen, trade_series)
tags: [concept, quant, statistics, hub]
source: claude
updated: 2026-11-27
---
# Time-Series Tests for Trading

## Definition
A short list of statistical tests that answer one practical question before you build a strategy: **is there structure
in this price or spread that a rule could use?** Each test has a null hypothesis ("nothing there"). A small p value
rejects it. A rejection says "something is there", never "this makes money". Costs, validation and forward testing
still apply (`config/risk.yaml`, backtest gates).

## The tests
| Test | Question it answers | Null hypothesis ($H_0$) | Rejection means | Trading use | Edgewise function |
|---|---|---|---|---|---|
| ADF, [[Stationarity and Unit Roots]] | Does the series wander with no anchor? | Unit root (wanders) | Series reverts to a level | Is a spread or ratio tradable against its mean? | `adf` |
| KPSS (not built) | Same, from the other side | Stationary | Unit root | Cross-check ADF | not built |
| Ljung-Box, [[Autocorrelation and Ljung-Box]] | Is there autocorrelation across many lags? | No autocorrelation up to lag $h$ | Past values help predict | Returns: usable direction. Squared returns: volatility clustering (GARCH). Trade R: Monte Carlo independence. | `ljung_box`, `trade_series` |
| Jarque-Bera, [[Fat Tails and Jarque-Bera]] | Are returns normal? | Skew 0 and kurtosis 3 | Not normal (fat tails, skew) | Gaps, sizing, VaR, Monte Carlo realism | `jarque_bera` |
| Variance ratio, [[Variance Ratio and Hurst]] | Do $q$-bar moves vary more or less than $q$ times 1-bar? | Random walk (VR = 1) | VR > 1 trend, VR < 1 reversion | Pick trend or reversion family | `variance_ratio` |
| Hurst, [[Variance Ratio and Hurst]] | How does the spread of changes scale with the horizon? | $H = 0.5$ (no formal test here) | Descriptive only | Beside the variance ratio, never alone | `hurst` |
| Engle-Granger, [[Cointegration and Pairs]] | Do two assets share a stationary spread? | No cointegration | Spread reverts | Pair hedge ratio and spread | `engle_granger` |
| Johansen, [[Cointegration and Pairs]] | How many stationary spreads in a basket? | Rank is at most $r$ | Rank is more than $r$ | Basket weights, half-life, z-score | `johansen` |
| Half-life (descriptive) | How fast does a spread close half the gap? | none | none | Check against the holding limit | `half_life` |

`profile(close)` runs ADF (on prices and returns), Ljung-Box (returns and squared returns), JB, variance ratios and
Hurst in one call, and turns them into plain-language readings and a regime label.

## Recommended order of work
1. **Returns distribution** ([[Fat Tails and Jarque-Bera]]). How fat are the tails, how skewed? This sets stop width,
   sizing and how much to trust any normal-based number.
2. **Autocorrelation** ([[Autocorrelation and Ljung-Box]]). Returns first, then squared returns. Does direction have
   memory, and does volatility cluster?
3. **Random-walk character** ([[Variance Ratio and Hurst]]). Trend, reversion or neither at the horizon you will trade.
4. **Stationarity** ([[Stationarity and Unit Roots]]). Only for a spread, ratio or residual you plan to trade against
   a mean.
5. **Cointegration** ([[Cointegration and Pairs]]). Only if step 4 points to a pair or a basket, and only if the short
   leg is tradable.
6. **Then** write the strategy spec, backtest with costs, and validate out of sample. The tests above choose the
   family. They do not replace the gates.

Volatility modelling ([[Stochastic Models]], [[Volatility Estimators]]) follows from steps 1 and 2: if squared returns
are autocorrelated, a time-varying volatility estimate is worth having for sizing. Breadth ([[Market Breadth]]) is
a cross-section filter: it answers "is the market taking part", which no single-series test can.

## Common mistakes
- **Testing prices instead of returns.** Prices have a unit root and look "structured". Test returns for direction
  and distribution, test a *spread* for stationarity.
- **Data snooping across many tests.** Eight tests on 800 stocks at four horizons is over twenty thousand p values. At
  5%, a thousand will "pass" by chance. State the list of tests **before** looking. Correct with Bonferroni
  (divide 0.05 by the number of tests) or Benjamini-Hochberg (controls the share of false discoveries). Confirm any
  finding on data not used to find it.
- **No multiple-testing correction inside one test.** The variance ratio at four horizons, Ljung-Box at ten lags:
  a single borderline result among many is weak.
- **Regime changes.** One stock can trend for two years and range for one, and "random walk" is the average. Test
  rolling or split windows and see if the result is stable.
- **Overlapping returns.** A 5-day return recomputed daily has autocorrelation by construction. Only the variance
  ratio, which accounts for it, may use overlapping windows. Do not Ljung-Box or t-test them.
- **Reading failure to reject as proof.** ADF and cointegration tests have low power on short samples. "Cannot reject"
  is not "random walk".
- **Illiquid stocks.** Stale prices and bid-ask bounce make fake reversion and fake negative autocorrelation. Check
  that the stock trades every day first.
- **Estimated hedge ratio on the full sample.** Lookahead. Estimate on data before the decision bar.
- **Significance is not size.** A tiny autocorrelation can be significant with 5,000 bars and vanish after costs.
- **Porting results across markets.** IDX, US, crypto and forex differ. Test each on its own data.

## Objective detection rule
Each note above has its own rule. Suggested gate (a proposal, not an Edgewise rule): choose a strategy family only when
its test result is significant at 5% **and** points the same way in at least two sub-periods. Both thresholds are
conventions, not measured edges.

## Parameters
Significance 0.05 (`ALPHA` in `diagnostics.py`). Lag counts, $q$ values and window length per test.

## Variants and where schools disagree
- Some quants rely mostly on the variance ratio and half-life and skip ADF.
- Some use Bayesian or rolling versions of these tests. More flexible, easier to overfit.
- Statistical significance and tradable profit are different things. Always measure net of costs.

## Pitfalls
See "Common mistakes". The main one is treating a test as a signal.

## Data required
Adjusted daily or intraday closes (log), enough bars per test (the notes give each minimum), a shared calendar for
multi-asset tests, and trade R values in entry order for the Monte Carlo checks.

## In Edgewise
- Module: `src/edgewise/quant/diagnostics.py`. Pure functions, no network. statsmodels supplies the reference
  statistics and critical-value tables.
- **Quant tab, Tests section** (`ui/src/quant/Tests.tsx`): `/api/quant/diagnostics` (single asset, `profile`) and
  `/api/quant/coint` (Johansen on a basket).
- **Stock analysis tab**: time-series block built in `src/edgewise/research/stock.py` from `diagnostics`.
- **Monte Carlo panel in the Tester**: `src/edgewise/backtest/montecarlo.py` adds an `independence` field from
  `trade_series` (Ljung-Box and Jarque-Bera on trade R).
- **strategy-lab and backtest-validator bots**: the intent is that the edge-critic and the validator check a strategy's
  family against the market's measured regime and read the Monte Carlo independence field. As of 2026-11-27 no file in
  `agents/` names these functions or notes (another session is wiring them).
- Measured on IDX data: [[2026-11-27 Time-series tests on IDX]].

Related: [[Probability and Statistics for Trading]], [[Stochastic Models]], [[Volatility Estimators]], [[Market Breadth]],
[[Quant]].

## Sources (checked 2026-11-27)
- statsmodels reference for each function: `adfuller`, `coint`, `kpss`, `coint_johansen`, `acorr_ljungbox`,
  `jarque_bera`, all under https://www.statsmodels.org/stable/generated/ (pages listed in the individual notes).
- Multiple-testing rules (Bonferroni, Benjamini-Hochberg): standard statistics, from memory and not re-fetched
  (unverified for this note).
- Individual papers are listed at the bottom of each linked note.
