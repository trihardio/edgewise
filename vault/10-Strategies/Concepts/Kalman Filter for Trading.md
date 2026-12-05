---
type: concept
status: draft
family: Quant
aliases: ['Kalman filter', 'State-space model', 'Dynamic hedge ratio', 'Adaptive hedge ratio', 'Local level model']
detector: not built (closest DSL idea: ema(x,n), an exponential filter with a fixed gain)
tags: [concept, quant, filter, pairs, time-series]
source: claude
updated: 2026-12-05
---
# Kalman Filter for Trading

## Definition
A way to track a quantity you cannot see directly, from noisy data, and update it one bar at a time. It keeps a best guess and a measure of how
unsure that guess is. Kalman (1960) gave the recursion. A state-space model has two equations:

$$\text{state: } x_t = F\,x_{t-1} + w_t,\;\; w_t\sim N(0,Q) \qquad \text{observation: } y_t = H_t\,x_t + v_t,\;\; v_t\sim N(0,R)$$

Each bar: **predict** the state and its variance, then **update** with the new observation. The gain K weights new data against the old guess:

$$\hat x_t = \hat x_{t|t-1} + K_t\,\big(y_t - H_t\hat x_{t|t-1}\big),\qquad K_t = \frac{P_{t|t-1}H_t'}{H_tP_{t|t-1}H_t' + R}$$

Two trading uses:
1. **Dynamic hedge ratio for a pair.** In [[Cointegration and Pairs]] the spread is $y_t - \beta x_t$ with a fixed $\beta$ from OLS. The real
   relation drifts. Let the state be $(\alpha_t, \beta_t)$ following a random walk, and the observation be $y_t = \alpha_t + \beta_t x_t + v_t$.
   The filter updates $\beta_t$ each bar; the one-step forecast error is the live spread, and its variance gives a built-in z-score.
2. **Trend estimation.** The simplest case is a local-level model (state = the "true" price, random-walk drift). Its steady-state filter is an
   exponential moving average, with a gain set by the ratio $Q/R$: more state noise means more weight on new prices.

## Why it should work
- **Relations drift.** Hedge ratios and trends change. A rolling OLS window forgets abruptly; a Kalman filter forgets smoothly.
- **Self-tuning weight.** The gain comes from noise estimates, not from a hand-picked window length. That is also its weakness: Q and R must be
  chosen or fitted, and the result is sensitive to them.
- **Risk, not behaviour.** It is an estimation tool. It creates no edge by itself; the edge, if any, is in the mean-reverting spread
  or the trend.

## Evidence in the literature
- Kalman (1960), "A New Approach to Linear Filtering and Prediction Problems", *Journal of Basic Engineering* 82(1), 35-45
  (DOI 10.1115/1.3662552). Developed for engineering; used in Ranger, Mariner and Apollo navigation.
- For pairs: practitioner and textbook treatments (Palomar's portfolio optimisation book, section 15.6; Chan's *Algorithmic Trading*, 2013, cited by
  others, not read here). They say the hedge ratio and mean change slowly and a Kalman state-space model handles this better than a fixed
  OLS fit. This is a modelling argument, not a tested return.
- **Contrary evidence.** A recent case study on one pair (PEP/KO) found that letting the hedge ratio adapt did **not** improve out-of-sample
  results, and the Kalman filter did worse than rolling OLS; the authors warn the sample had only 1 and 5 trades. One small case, but it
  shows the risk of assuming adaptivity helps.
- One guide argues the filter earns its complexity only if its innovations or hedge errors improve after turnover and parameter-selection costs.
- **Decay.** Not a return predictor; McLean and Pontiff (2016) does not apply directly.

## Emerging markets / Indonesia evidence
None found for Kalman pairs or trend filters on IDX. A practical limit: IDX retail cannot short (`short_selling: false` in
`config/markets.yaml`), so a pair (long one leg, short the other) cannot be traded on IDX as a stock pair. Pairs are more natural on crypto
perpetuals, or on US and forex instruments where shorting works. A trend or relative-value **signal** from the filter can still inform a
long-only pick.

## How it backs a confluence in Edgewise
Hypothesis only.
- **Pairs:** a z-score of the Kalman innovation beyond 2 as an entry for a long-short crypto pair. The DSL is built for one symbol; I did not
  find a two-symbol function in `docs/strategy-dsl.md`, so a spread rule is not expressible today.
- **Trend on one symbol:** the local-level Kalman filter is an EMA with a fitted gain. `ema(close,n)` is the same family with gain $2/(n+1)$.
  So `close > ema(close,20)` already captures most of it. A Kalman trend is worth building only if the adaptive gain improves a measured result.
- **Relative strength vs benchmark:** a dynamic beta (state = $\beta_t$ against the index) is a Kalman problem and links to
  [[CAPM and Beta]], where rolling beta is noisy.

## In Edgewise
- Function: not built.
- Who reads it: strategy-lab designer and edge-critic (is the spread stationary: [[Stationarity and Unit Roots]]), backtest validator (the filter
  must use only past data: it does by construction if run forward; smoothing backwards is lookahead), research technicals not needed, screener (pair candidates).

## The Models-tab page and a measured comparison with an EMA (2026-12-05)
Quant, Models, Kalman filter runs a **local linear trend** (state = level and trend, one noise number Q for how fast they drift, one R for tick noise) on
log price in basis points, one observation per bar: a 1-second bar for Binance spot (live), otherwise the shortest bar the source has
(a closed market replays its last session, one bar a second). Q and R are fitted by maximum likelihood on the innovations
(`src/edgewise/quant/kalman.py`, scipy); the browser continues it per tick with `ui/src/quant/lab/kalmanmath.ts`, checked against Python to 1e-9.
Checks in `tests/test_kalman.py`: Q and R recovered from a simulated series (n = 2000: Q within 25%, R within 12%; n = 300: 45% and 30%), the steady-state
gain equals the Riccati solution to 1e-9, no row uses a later observation.

The local linear trend with its steady-state gains is Holt's two-parameter exponential smoothing; the local-level special case is the EMA described above.
**Measured against an EMA at equal smoothness** (equal variance of the smoothed series' changes), tuned in sample, scored out of sample:
- On real 1-minute and 1-second prices (10 series) and at heavier smoothing (4 series, 3 more levels) the Kalman level lags **more** than the EMA, not less,
  and predicts the next tick worse (mean squared error 13 to 44% higher; every bootstrap interval is above 1).
- It lags less only when the series really has a persistent trend: simulated, delay 0.00 bars against the EMA's 2.07; with no trend in the truth it is
  equal on delay (1.34 against 1.41) and 8% worse on error.
Full numbers and method: [[2026-12-05 Kalman filter vs EMA, measured]]. So the adaptive gain is not a free improvement on `ema(close,n)`; the trend term earns its place only
where trends persist, which 1-minute crypto, forex, futures and stock prices did not show in this sample. No edge is claimed.

## Sources
- Kalman 1960: https://www.cs.unc.edu/~welch/kalman/kalmanPaper.html ; https://www.cs.yale.edu/homes/yry/readings/general/Kalman1960.pdf (checked 2026-11-27)
- Palomar, Kalman pairs trading: https://bookdown.org/palomar/portfoliooptimizationbook/15.6-kalman-pairs-trading.html (checked 2026-11-27)
- PEP/KO case study (arXiv id as returned by search; not opened): https://arxiv.org/pdf/2609.35359 (checked 2026-11-27)
- Other: https://www.quantt.co.uk/resources/kalman-filter-for-finance ; https://www.quantconnect.com/forum/discussion/6826/from-research-to-production-kalman-filters-and-pairs-trading/ (checked 2026-11-27)
