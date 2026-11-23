---
type: moc
family: Quant
tags: [moc, quant]
updated: 2026-11-24
---
# Quant analysis: concept map

**Quant analysis** turns a trading idea into a rule a computer can run. The rule is then measured on data it was not
tuned on, with realistic costs, and the result is checked against luck. In Edgewise that loop is: strategy YAML (the DSL)
→ backtest with costs → in-sample vs out-of-sample → walk-forward → Monte Carlo → `config/risk.yaml → backtest_gates`
→ forward test. These notes are the maths underneath it.

| Note | What it gives you | Where Edgewise uses it |
|---|---|---|
| [[Probability and Statistics for Trading]] | Expectancy, distributions (fat tails, gamma, Poisson), significance, overfitting | Backtest stats, Monte Carlo, gates |
| [[Linear Algebra for Trading]] | Covariance, portfolio variance w′Σw, PCA, regression β | Correlation clusters in `risk.yaml`, portfolio risk |
| [[Calculus for Trading]] | Sensitivities (Greeks), Taylor expansion, optimisation (Kelly) | Sizing, option risk, gradient-free tuning |
| [[Stochastic Calculus for Trading]] | Brownian motion, Itô's lemma, GBM, volatility drag, Black-Scholes, delta hedging | Monte Carlo paths, volatility, options |

## Measured facts these notes rest on (2026-11-24, `scripts/concept_figures.py`)
- BTC daily returns have **excess kurtosis 16.0**: 19 days beyond 4σ where a normal curve expects 0.21.
- Nine years of BTC's mean daily return have a **t-stat of only 1.30**: not significant at 5%.
- 8 large crypto coins: **one factor explains 83%** of daily variance; that is about 1.4 independent bets.
- Itô's volatility drag in real data: BTC's mean simple minus mean log return = 0.0613%/day vs σ²/2 = 0.0619%/day.
- A delta-hedged short call at 20% implied made money on 100% of paths at 16% realised vol and on 0.1% at 24%.
- Pullbacks on BTC 4h do not cluster at Fibonacci levels ([[Fibonacci Retracement]]).

## Reading order
Probability first (it decides whether any result is real), then linear algebra (portfolios), then calculus,
then stochastic calculus.
