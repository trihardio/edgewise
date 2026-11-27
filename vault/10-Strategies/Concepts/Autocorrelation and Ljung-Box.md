---
type: concept
status: draft
family: Quant
aliases: ['Ljung-Box', 'Serial correlation', 'Autocorrelation', 'ACF', 'Portmanteau test', 'Volatility clustering test']
detector: edgewise.quant.diagnostics:ljung_box, trade_series
tags: [concept, quant, statistics, volatility]
source: claude
updated: 2026-11-27
---
# Autocorrelation and Ljung-Box

## Definition
**Autocorrelation** at lag $k$ is the correlation of a series with itself $k$ bars earlier:

$$\hat\rho_k = \frac{\sum_{t=k+1}^{T}(r_t-\bar r)(r_{t-k}-\bar r)}{\sum_{t=1}^{T}(r_t-\bar r)^2}$$

Positive $\hat\rho_1$ means an up day tends to follow an up day (momentum). Negative means reversal.

The **Ljung-Box test** checks many lags at once, so you do not cherry-pick the one that looks good:

$$Q = T(T+2)\sum_{k=1}^{h}\frac{\hat\rho_k^{2}}{T-k}\;\sim\;\chi^2_h$$

- $H_0$: $\rho_1 = \rho_2 = \dots = \rho_h = 0$. No autocorrelation up to lag $h$.
- Large $Q$, small p value: reject. Some lag has structure.
- It is a small-sample correction of the older Box-Pierce statistic $T\sum\hat\rho_k^2$.

## What to expect
| Series | Usual result | Why |
|---|---|---|
| Daily returns, liquid markets | Mostly pass (no strong autocorrelation) | A roughly efficient market leaves little linear pattern. Passing does not mean no edge, only no *linear, lagged* edge. |
| **Squared (or absolute) returns** | **Fail badly** | Big moves follow big moves. This is **volatility clustering**. It is why [[Stochastic Models]] has GARCH. |
| Illiquid stocks | Often negative $\hat\rho_1$ | Stale prices and bid-ask bounce (below) |
| A trending asset on 1-hour bars | Can be positive | Intraday momentum. Test, do not assume. |

Squared returns failing says volatility is forecastable. It says nothing about direction. See [[Volatility Estimators]].

## Use it four ways
1. **On returns**: is there usable direction at some lag?
2. **On squared returns**: do I need a time-varying volatility model for sizing and stops?
3. **On model residuals**: did my model (AR, GARCH, a regression) capture the structure? Residuals should look like
   white noise. See the degrees-of-freedom point below.
4. **On a strategy's trade results**: see the Monte Carlo section.

## Degrees of freedom on residuals
If the series is the residual of a model with $m$ fitted parameters (an ARMA(p,q) has $p+q$), the statistic is compared
with $\chi^2_{h-m}$, not $\chi^2_h$. Using $h$ gives a critical value that is too high, so the test **rejects too
rarely** and bad models pass. The Edgewise `ljung_box(r, lags, fitted=m)` takes `fitted` for this.
On raw returns, $m = 0$.

## Illiquid stocks: fake autocorrelation
- **Stale prices.** A stock that did not trade today shows yesterday's close. The "return" is zero, then the next day
  carries two days of news. That produces positive autocorrelation in thin stocks that follow the index.
- **Bid-ask bounce.** Trades alternate between bid and ask with no change in value. That gives **negative**
  first-order autocorrelation (Roll, 1984).
- Both are artefacts of how prices are recorded. They are not edges you can trade, because you pay the spread too.
  Many IDX small caps are in this group. Check that a stock trades every day before reading its autocorrelation:
  count flat bars (zero return) and zero-volume days first.

## Use on a strategy's trade R series
The Monte Carlo bootstrap in the Tester reshuffles trade results as if each trade were independent. If trades come in
streaks (wins follow wins, a losing regime produces several losses in a row), shuffling **understates drawdown**.

Test: take the trades in **entry order**, convert each to R (profit in units of risk), run Ljung-Box on the series.

- p >= 0.05: no evidence of dependence. The independent bootstrap is fair.
- p < 0.05: trades cluster. Use a block bootstrap (resample runs of trades) and treat the plain drawdown number as too low.
- Few trades make the test weak. Edgewise returns nothing under 30 trades.

Pair it with [[Fat Tails and Jarque-Bera]] on the same R series: the bootstrap also assumes the R distribution keeps its
tails.

## Objective detection rule
`ljung_box(r, lags=10, fitted=0)` returns Q, p, the lag count, the degrees of freedom and `structure` (True when p is
below 0.05). It needs more than
`lags + fitted + 10` values. `profile(close)` runs it on returns and on squared returns of the last 1,500 closes.
`trade_series(r, lags=5)` runs it on trade R, with lags capped at one fifth of the trade count.

## Parameters
- `lags` $h$. A common rule is about $\ln T$ for returns, 10 or 20 for daily data. Too many lags dilute a real effect at
  lag 1. Too few miss a weekly cycle.
- `fitted`: parameters of the model that produced the residuals.

## Variants and where schools disagree
- **Box-Pierce**: simpler, worse in small samples.
- **Engle's ARCH-LM test**: tests squared returns for clustering directly, with a regression. Same message as
  Ljung-Box on squared returns. Not built.
- **Heteroskedasticity-robust** versions exist. Ljung-Box assumes the series is homoskedastic, which squared-return
  clustering breaks, so a rejection on raw returns during a volatile spell can be partly a variance effect. The
  [[Variance Ratio and Hurst]] z* statistic is robust to this.
- Some practitioners prefer plotting the ACF with confidence bands. The Q test is the same idea in one number.

## Pitfalls
- **Overlapping returns** (a 5-day return recalculated every day) have autocorrelation built in. Do not test them.
- **Many assets, many tests.** One in twenty will reject by chance at 5%. See [[Time-Series Tests for Trading]].
- **A rejection is not a strategy.** Statistical significance at lag 1 of 0.03 can vanish after costs.
- **Lookahead.** A signal built from $\hat\rho$ must use data up to the decision bar only.

## Data required
Returns (log or simple) of at least about 50 bars, more for several lags. For trade R: at least 30 trades, in entry
order.

## In Edgewise
- Function: `ljung_box` and `trade_series` in `src/edgewise/quant/diagnostics.py`; `profile` runs it on returns and squared returns.
- Quant tab, Tests section: Ljung-Box on returns and squared returns of an asset (`/api/quant/diagnostics`).
- Stock analysis tab: time-series block (`research/stock.py`).
- Monte Carlo panel in the Tester: `backtest/montecarlo.py` returns an `independence` field from `trade_series`, the
  check described above.
- strategy-lab and backtest-validator bots: wiring to be checked. As of 2026-11-27 no agent file mentions these functions.
- Measured on IDX: see [[2026-11-27 Time-series tests on IDX]].

Hub: [[Time-Series Tests for Trading]]. Related: [[Fat Tails and Jarque-Bera]], [[Stochastic Models]],
[[Volatility Estimators]], [[Probability and Statistics for Trading]].

## Sources (checked 2026-11-27)
- Ljung, G. M. and Box, G. E. P. (1978). On a measure of lack of fit in time series models. *Biometrika* 65(2),
  297-303. doi:10.1093/biomet/65.2.297
- Roll, R. (1984). A Simple Implicit Measure of the Effective Bid-Ask Spread in an Efficient Market. *Journal of
  Finance* 39(4), 1127-1139. (from memory, not re-fetched: unverified)
- statsmodels `acorr_ljungbox` (the `model_df` argument is the degrees-of-freedom adjustment used here):
  https://www.statsmodels.org/stable/generated/statsmodels.stats.diagnostic.acorr_ljungbox.html
