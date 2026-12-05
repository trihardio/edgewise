---
type: concept
status: draft
family: Quant
aliases: ['Random walk hypothesis', 'Martingale', 'Efficient Market Hypothesis', 'EMH', 'Weak-form efficiency', 'Square-root-of-time rule']
detector: edgewise.quant.diagnostics (variance_ratio, hurst, regime, ljung_box)
tags: [concept, quant, statistics, efficient-markets, random-walk]
source: claude
updated: 2026-12-05
---
# Random Walk

## Definition
A price follows a **random walk** if each step is a fresh draw that the past does not help to predict. For the log
price p(t):

p(t) = p(t − 1) + μ + e(t)

where μ is a constant drift and the shocks e(t) have mean zero and variance σ². Add n steps: S(n) = e(1) + ... + e(n).

- **Mean:** E[S(n)] = nμ. Drift grows in proportion to n.
- **Variance:** Var(S(n)) = nσ², because the shocks do not correlate and each adds σ². So the standard deviation of the
  spread is **σ x sqrt(n)**: it grows with the square root of time, not with time. A 1% daily σ gives 1% x sqrt(252) =
  15.9% over a year.
- **Typical distance:** for normal steps the average absolute distance from the start is σ x sqrt(2n / pi). A check on
  200,000 simulated 100-step walks of ±1 gave variance 100.3 (theory 100) and mean absolute distance 7.98 (theory 7.98)
  (run while writing this note, not saved in the repo).
- **Signal against noise:** the drift is nμ and the noise is σ sqrt(n), so the t-statistic of the mean return is
  μ x sqrt(n) / σ. It grows only with sqrt(n). Nine years of BTC's mean daily return reach a t-statistic of only 1.30
  ([[Quant]], measured facts).

**Three levels of "random"**, from strongest to weakest:
1. **Independent, identically distributed (iid) shocks.** The whole distribution is the same every step.
2. **Martingale differences.** E[e(t) | everything known at t − 1] = 0. The next move has mean zero given the past, but
   its variance may change. Volatility clustering and fat tails are allowed.
3. **Uncorrelated shocks.** No linear link between steps, but dependence in other forms is allowed.

Each level implies the next. A **martingale** is a price whose expected next value is today's value:
E[P(t + 1) | past] = P(t). A positive risk premium gives prices a drift, so the martingale property is about prices
adjusted for that premium.

**Efficient markets.** Fama (1970) defines a market as efficient when prices fully reflect an information set. The weak
form uses past prices only, the semi-strong form all public information, the strong form all information. The claim
can only be tested together with a model of the expected return (the joint hypothesis), so a failed test does not
say which of the two failed. A random walk is a sufficient case, not a necessary one: a market can be efficient with
a time-varying premium. (Samuelson, 1965, "Proof that properly anticipated prices fluctuate randomly" gave the first
martingale argument; standard reference, not re-read: unverified.)

## Objective detection rule
Tests in `src/edgewise/quant/diagnostics.py`, on log prices, using only past data:
1. **Variance ratio** VR(q) = Var(q-bar return) / (q x Var(1-bar return)) for q = 2, 5, 10, 20, with the
   heteroskedasticity-robust z-statistic (see [[Variance Ratio and Hurst]]). Under a random walk VR = 1. VR above 1 is
   trending (positive autocorrelation), below 1 mean-reverting.
2. **Ljung-Box** on volatility-scaled returns, not raw returns ([[Autocorrelation and Ljung-Box]]).
3. `regime()` returns random walk, trending or mean-reverting from the four ratios.
4. Fail to reject = the data are consistent with a random walk at that horizon and size. It does not prove one.
5. A rejection is a statement about the past sample. Use it to design a rule, then test the rule on later data.

## Parameters
Horizons q, the return frequency, the significance level, the window, how returns are scaled (a volatility model
such as GARCH or EWMA), and whether prices are adjusted.

## Variants and where schools disagree
- **Lo and MacKinlay (1988)** tested weekly U.S. stock returns for 1962-1985 and rejected the random walk for the whole
  sample and every subperiod, for aggregate indexes and size-sorted portfolios. The rejections came largely from small
  stocks and could not be attributed fully to infrequent trading or to time-varying volatility. They stress that the
  rejection does not support a mean-reverting stationary model; it fits a particular nonstationary alternative better
  (abstract).
- **Efficient-market school:** prices are close enough to a martingale that costs remove any edge. **Behavioural
  school:** momentum over months and reversal at long horizons are real and come from slow or over-reacting investors.
  Lemma's own notes on both are [[Time-Series Momentum]], [[Cross-Sectional Momentum]] and [[Short-Term Reversal]].
- **Geometric Brownian motion** is the continuous-time random walk of log prices ([[Stochastic Calculus for Trading]],
  [[Itô's Lemma]]). **Stochastic volatility and jump models** keep the martingale property but change the shocks
  ([[Stochastic Models]]).
- **Predictable variance, unpredictable mean.** GARCH-type models say the size of the next move is forecastable while its
  direction is not. That is a martingale with changing σ.

## Pitfalls
- **Raw tests are fooled by volatility clustering.** A random walk with clustered volatility still fails raw
  Ljung-Box. Scale returns first or use the robust statistic.
- **Stale prices look like mean reversion.** A stock that does not trade each day has fake negative autocorrelation.
- **Fail to reject is not proof.** With a short sample the test has little power against small effects.
- **Rejection is not an edge.** Costs, lot sizes and tick sizes can remove a small autocorrelation.
- **Horizon matters.** A series can be a random walk day to day and still trend over months.
- **Multiple testing.** Four horizons on 800 stocks gives many false rejections at 5%.
- **sqrt(time) scaling needs the right conditions.** It fails when returns correlate or volatility changes inside the
  window. Use it for a first estimate of a stop or a band, not for tail risk.

## Data required
Adjusted closes at the test frequency, long enough for the longest horizon (at least 20 x q bars), and a liquidity
filter.

## In Lemma
**Shown:** Quant → Risk (round 9), for any Quant asset or IDX stock, from `src/edgewise/quant/risk.py`.

Measured in [[2026-11-27 Time-series tests on IDX]] (IDX stocks and the IHSG; scripts under `quantlab/`):
- **Size check by simulation.** 400 simulated random walks with GARCH(1,1) volatility and Student-t(4) shocks, which have
  no autocorrelation by construction: raw Ljung-Box(10) rejected 78.5% of them, Ljung-Box on volatility-scaled returns
  4.0%, the robust variance ratio at q = 10 rejected 3.7%.
- **Autocorrelation.** Raw Ljung-Box flagged 65% of liquid stocks. On volatility-scaled returns that fell to 21%, and the
  median lag-1 autocorrelation is +0.009.
- **Variance ratios, 165 liquid stocks.** `regime()` over the four horizons: 92 random walk, 54 trending, 19
  mean-reverting. Where they reject, trending beats mean-reverting about 3 to 1. Illiquid stocks look mean-reverting
  because of stale prices (median VR(10) 0.900 for stocks trading under Rp 0.5 bn a day).
- **IHSG:** VR 1.04, 1.06, 1.11, 1.10 at q = 2, 5, 10, 20; none significant (p 0.34 to 0.58): random walk. The LQ45
  index: Hurst 0.48, all variance ratios not significant.

So IDX is close to a random walk after volatility scaling, with a trending minority among liquid stocks. The note's
verdict: no test gave an entry or filter that passed in sample and out of sample without cutting the demo gain;
[[Market Breadth]] is still the only filter that did.

Where the random walk is used in the app: Monte Carlo paths and expected-move bands (82% of next-day S&P 500 moves fell
inside VIX / sqrt(252), see [[VIX]]). The trade-order shuffle in the
Monte Carlo gate assumes independent trades, which the same note found too optimistic for trend strategies
([[Maximum Drawdown and Time Under Water]]).

## Sources (checked 2026-12-05)
- Lo, A. W. and MacKinlay, A. C. (1988). Stock Market Prices Do Not Follow Random Walks: Evidence from a Simple
  Specification Test. *Review of Financial Studies* 1(1), 41-66. https://ideas.repec.org/a/oup/rfinst/v1y1988i1p41-66.html
  (abstract read; also NBER Working Paper 2168).
- Fama, E. F. (1970). Efficient Capital Markets: A Review of Theory and Empirical Work. *Journal of Finance* 25(2),
  383-417. https://ideas.repec.org/a/bla/jfinan/v25y1970i2p383-417.html (bibliographic record only; the three forms are
  the standard reading of the paper).
- Samuelson, P. A. (1965). Proof that properly anticipated prices fluctuate randomly. *Industrial Management Review*
  6(2), 41-49 (unverified: not located).

## Links
[[Variance Ratio and Hurst]] · [[Stochastic Models]] · [[Autocorrelation and Ljung-Box]] ·
[[Stationarity and Unit Roots]] · [[Fat Tails and Jarque-Bera]] · [[Time-Series Tests for Trading]] ·
[[Stochastic Calculus for Trading]] · [[Itô's Lemma]] · [[Probability and Statistics for Trading]] · [[Quant]]
