---
type: concept
status: draft
family: Quant
aliases: ['Probability', 'Statistics', 'Fat Tails', 'Gamma Distribution', 'Expectancy']
detector: edgewise.backtest (stats, montecarlo)
tags: [concept, quant, math]
source: claude
updated: 2026-11-24
---
# Probability and Statistics for Trading

## Definition
Probability describes what returns *could* do; statistics decides whether what a backtest *did* is more than luck. Every
strategy claim in Edgewise is a statistical claim.

## The pieces you use
**Expectancy** (per trade, in R): E = p × avgWin − (1 − p) × avgLoss. A 40% win rate at 2R wins and 1R losses gives
E = 0.4 × 2 − 0.6 × 1 = +0.2R per trade, before costs.

**Distributions**
| Distribution | Where it shows up | Formula / facts |
|---|---|---|
| Normal | The textbook model of returns | Wrong in the tails for every market Edgewise trades (measured below) |
| Lognormal | Prices under geometric Brownian motion | ln(S_T) is normal; see [[Stochastic Calculus for Trading]] |
| Student-t | Fat-tailed returns | ν (degrees of freedom) small = fat tails; ν → ∞ = normal |
| Poisson | Counts per interval (trades per second) | variance = mean |
| Exponential / **Gamma** | Waiting times; sums of k exponentials | f(x; α, β) = β^α x^(α−1) e^(−βx) / Γ(α), mean α/β, variance α/β² (Wikipedia, "Gamma distribution") |
| Negative binomial | Bursty counts | A Poisson whose rate is itself gamma-distributed: variance > mean |

**Inference**
- Standard error of a mean = s / √n. The t-stat of a mean return = mean / (s / √n). About |t| > 2 is the usual 5% bar.
- **Multiple testing:** try 100 parameter sets and the best will look significant by luck. Correct for it: hold-out data,
  walk-forward, or the deflated Sharpe ratio (Bailey & López de Prado, 2014).
- **Monte Carlo / bootstrap:** resample the trade list to see the spread of outcomes the same edge could have produced.
  Edgewise's Strategy Tester has a Monte Carlo tab (D-020).

## Objective rules Edgewise applies
`config/risk.yaml → backtest_gates`: at least 100 trades, profit factor ≥ 1.3, max drawdown ≤ 25%, expectancy ≥ 0.15R,
out-of-sample ≥ 50% of in-sample, survives 2× costs, Monte Carlo 95th-percentile drawdown ≤ 35%. A strategy is not
"profitable" until it passes them and a forward test.

## Pitfalls
- Assuming normal returns understates crash risk by orders of magnitude.
- Small samples: 30 trades at a 50% win rate have a 95% interval of roughly 32–68% for the true win rate.
- Survivorship: a screen of today's listed coins forgets the dead ones.

## Measured (2026-11-24)
**BTC daily log returns**, BINANCE:BTCUSDT 2017-08-18 → 2026-11-22, 3,384 days:

| Stat | Value | A normal distribution would give |
|---|---|---|
| sd | 3.52% a day | |
| skew | −0.95 | 0 |
| excess kurtosis | **15.99** | 0 |
| days beyond 3σ | 55 | 9.1 |
| days beyond 4σ | **19** | 0.21 |
| worst / best day | −50.3% / +20.3% (log) | |
| Student-t fit | ν = 2.33 | ν = ∞ |

![[assets/concepts/btc-return-distribution.png]]

**Is BTC's average day even significant?** Mean 0.0786% a day, sd 3.517%, n = 3,384:
t = 0.0786 / (3.517 / √3384) = 0.0786 / 0.0605 = **1.30**. Nine years of the best-known bull market does not clear t = 2
on daily data. Real edges are small next to noise; that is why the gates exist.

**Gamma in the order flow:** trades per second in the 12-minute BTC [[Footprint]] window had mean 53.3 and variance 5,746.
That is a dispersion index of **108** (a Poisson process gives 1). A negative binomial fits; it is a Poisson whose rate
is gamma-distributed with shape ≈ **0.50**. Orders arrive in bursts, not evenly.

![[assets/concepts/trade-arrivals-btc.png]]

## Data required
Returns or trade lists; any market.

## Used by
- Every backtest report (`vault/40-Backtests/`), walk-forward and the Monte Carlo tab.

## Connections (2026-11-27)
- **The test toolkit:** the shape, memory and trend tests now have their own notes. Start at [[Time-Series Tests for Trading]]: [[Fat Tails and Jarque-Bera]], [[Autocorrelation and Ljung-Box]], [[Stationarity and Unit Roots]], [[Variance Ratio and Hurst]], [[Cointegration and Pairs]].
- **Fat tails beyond BTC:** the measured table here is BTC only. For IDX, all 165 liquid stocks reject normality (median excess kurtosis 6.8, IHSG 13.5) in [[2026-11-27 Time-series tests on IDX]].
- **Independence:** the Monte Carlo shuffle assumes trades are independent. In [[2026-11-27 Time-series tests on IDX]], real-order drawdowns sit above the shuffle's 95th percentile for five IDX strategies, so read the block-bootstrap figure and treat it as a floor.
- **Multiple testing:** the deflated Sharpe ratio is now its own note: [[Deflated Sharpe Ratio and Backtest Overfitting]]. Related: [[Kelly Criterion]], [[Triple Barrier and Meta-Labeling]].
- **Use:** backs or vetoes every claim in every market through `backtest_gates`. Measured (BTC table here; IDX in [[2026-11-27 Time-series tests on IDX]]).
