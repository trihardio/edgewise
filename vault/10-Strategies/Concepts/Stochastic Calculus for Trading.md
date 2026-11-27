---
type: concept
status: draft
family: Quant
aliases: ['Stochastic Calculus', 'Ito', "Itô's Lemma", 'GBM', 'Brownian Motion', 'Black-Scholes', 'Delta Hedging', 'Gamma Scalping', 'Ornstein-Uhlenbeck']
detector: none (figure code in scripts/concept_figures.py:hedging)
tags: [concept, quant, math, options]
source: claude
updated: 2026-11-25
---
# Stochastic Calculus for Trading

## Definition
Calculus for quantities that move randomly. Ordinary calculus assumes smooth paths. Prices are not smooth: over a short
time dt a price moves by about √dt, not dt. So the squared move does not vanish, and a second-order term appears that
ordinary calculus drops. That term explains volatility drag, the Black-Scholes equation and delta-hedged P&L.

## The pieces you use
- **Brownian motion W_t:** independent increments, W_(t+dt) − W_t ~ N(0, dt). Its key property: (dW)² = dt (quadratic
  variation). Squared noise adds up to time.
- **Geometric Brownian motion (GBM):** dS = μ S dt + σ S dW. The standard model for a price; log returns come out
  normal (fat tails are missing, see [[Probability and Statistics for Trading]]).
- **Itô's lemma** (full note: [[Itô's Lemma]], incl. jumps, the VIX as a log contract and GEX): for f(S, t), df = f_t dt + f_S dS + ½ f_SS (dS)², with (dS)² = σ² S² dt. Applied to ln S:
  d(ln S) = (μ − ½σ²) dt + σ dW. The **−½σ²** is **volatility drag**: the typical (median) growth is below the average
  return, and more volatility makes the gap bigger.
- **Black-Scholes:** hedge an option with Δ shares and the dW term cancels. No-arbitrage then gives
  Θ + ½σ²S²Γ + rSΔ − rC = 0.
- **Delta-hedged P&L** (the formula in Rassam's screenshots): for a *short*, delta-hedged option over dt,
  dΠ ≈ ½ Γ S² (σ²_implied − σ²_realised) dt. Theta pays the seller; gamma charges them. Who wins depends only on whether
  the stock moves more (realised) or less than the price assumed (implied).
- **Ornstein–Uhlenbeck (mean reversion):** dX = θ(μ − X) dt + σ dW; half-life = ln 2 / θ. This is the model behind
  [[Pairs Trading]] spreads.

## Objective detection rule
Not a pattern. Used for simulation (Monte Carlo paths), volatility estimates and option pricing.

## Measured (2026-11-24)
**Volatility drag in real data:** BTC daily, 2017-08-18 → 2026-11-22. The mean simple return minus the mean log return =
**0.0613%** a day. Itô predicts σ²/2 = **0.0619%** a day. They match to 1%.

**Delta hedging, simulated:** sell one call at 20% implied (premium 10.45; K = 100, r = 5%, 1 year), hedge once a day,
2,000 GBM paths per case, no costs:

| Realised vol | Mean P&L | In profit | 5th–95th percentile | Theory: C(20%) − C(real), at expiry |
|---|---|---|---|---|
| 16% | **+1.55** | 100.0% | +0.60 to +2.65 | +1.57 |
| 20% | −0.02 | 47.9% | −0.75 to +0.71 | 0.00 |
| 24% | **−1.57** | 0.1% | −3.07 to −0.45 | −1.58 |

The mean P&L is the price difference between the two vols, as the formula says. The spread around it comes from hedging
once a day instead of continuously.

![[assets/concepts/delta-hedge-pnl.png]]

## Where it matters for Edgewise
- **Monte Carlo:** GBM paths understate crashes (BTC excess kurtosis 16). Prefer bootstrapping real returns or trades.
- **Volatility:** realised vs implied is the variance risk premium. Crypto options (e.g. Deribit) are not in Edgewise's
  data yet.
- **Sizing by volatility:** `hist_vol()` already annualises log-return volatility; realised vol over the last 365 days on
  BTC was **44.3%**.

## Pitfalls
GBM's constant σ and normal returns are wrong for crypto and wrong in crashes. Discrete hedging plus costs eat the edge
of short-vol trades; the profitable 16% case above has no costs.

## Data required
Returns (any market); option chains for implied vol.

## Used by
- Monte Carlo in the Strategy Tester; [[Itô's Lemma]], [[VIX]], [[Gamma Exposure (GEX)]] (Quant → Volatility tab).

## Connections (2026-11-27)
- **GBM vs fat tails:** the model has normal returns. See [[Fat Tails and Jarque-Bera]]. IDX liquid stocks reject normality in [[2026-11-27 Time-series tests on IDX]].
- **Mean reversion:** the Ornstein-Uhlenbeck spread needs a stationary spread, which [[Stationarity and Unit Roots]] and [[Cointegration and Pairs]] test. IDX pairs failed out of sample.
- **Simulation:** GBM paths understate crashes, and in [[2026-11-27 Time-series tests on IDX]] the shuffle Monte Carlo understated drawdowns for the trend strategies. Prefer a block bootstrap.
- **Latent state:** an OU or hedge ratio observed with noise is the case for [[Kalman Filter for Trading]] (hypothesis).
- **Use:** background for simulation and option P&L, not a signal. It vetoes short-vol sizing when realised volatility could exceed implied. Measured in simulation only.
