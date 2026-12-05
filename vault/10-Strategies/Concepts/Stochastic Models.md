---
type: concept
status: draft
family: Quant
aliases: ['Heston', 'Heston Model', 'Stochastic Volatility', 'GARCH', 'Merton Jump Diffusion', 'Jump Diffusion', 'Mean Reversion Half-Life', 'CIR', 'SABR', 'Local Volatility', 'Rough Volatility', 'Hawkes', 'Bates', 'Poisson Jumps', 'Geometric Brownian Motion']
detector: edgewise.quant.stochastic:heston, fit_garch, garch_oos, fit_jumps, fit_ou, ou_oos
tags: [concept, quant, options, volatility, models]
source: claude
updated: 2026-11-26
---
# Stochastic Models

## Definition
A stochastic model writes a price (or its volatility) as a random process. The plain random walk, geometric Brownian
motion (see [[Stochastic Calculus for Trading]]), assumes constant volatility and bell-curve returns. Both are wrong in
ways that cost money: volatility moves, big days cluster, and tails are fat. Each model below repairs one of those.
None of them predicts direction. They describe **how far and how wildly** a price can move, which is what stops and
position size need.

## The family
| Model | Equation (short) | What it adds | In Edgewise |
|---|---|---|---|
| Geometric Brownian motion | dS = μS dt + σS dW | Baseline: constant σ, normal log returns | The yardstick in every panel |
| **Heston** (1993) | dS = μS dt + √v S dW₁; dv = κ(θ − v) dt + σ√v dW₂; corr(dW₁, dW₂) = ρ | Volatility is random, returns to a long-run level θ at speed κ, and moves with the price (ρ). Gives skew and a term structure | Fitted to live option quotes: Quant → Stochastic |
| Cox-Ingersoll-Ross (1985) | dv = κ(θ − v) dt + σ√v dW | Mean reversion that cannot go negative. It is Heston's variance line. Feller condition 2κθ ≥ σ²: variance never touches zero | Inside Heston |
| **GARCH(1,1)** (Bollerslev 1986) | h(t+1) = ω + α r(t)² + β h(t) | Volatility clusters. Forecast decays to ω / (1 − α − β) with half-life ln 0.5 / ln(α + β) | Fitted per asset |
| **Merton jump diffusion** (1976) | GBM + Poisson(λ) jumps of size N(μ_J, σ_J²) | Sudden moves: fat tails, gaps | Fitted per asset |
| **Ornstein-Uhlenbeck** / Vasicek (1977) | dX = κ(μ − X) dt + σ dW | A level pulled to its mean; half-life ln 2 / κ | Fitted to log VIX, VIX3M, VVIX, VXN |
| Bates (1996) | Heston + Merton jumps | Repairs the short expiries Heston misses | Not built: more parameters than free quotes pin down |
| SABR (Hagan et al. 2002) | dF = σF^β dW₁; dσ = νσ dW₂ | One smile per expiry; the standard for rates and FX options | Not built: no free rates or FX option quotes |
| Local volatility (Dupire 1994) | σ = σ(S, t) read off the surface | Reprices every option exactly | Not built: needs a smooth, arbitrage-free surface |
| Rough volatility (Gatheral, Jaisson, Rosenbaum 2018) | log-volatility is a fractional Brownian motion, Hurst ≈ 0.1 | Fits short smiles with few parameters | Not built: needs intraday realised variance |
| Hawkes process | each event raises the rate of the next | Liquidation cascades, trade bursts | Not built: needs tick data |

## Objective detection rule
Not a pattern. Each model is a fit with a stated check (`src/edgewise/quant/stochastic.py`):
- **Heston**: the five parameters minimise (model price − market price) / vega over every quoted point of the surface
  from `vol.surface` (bid/ask mid, out-of-the-money options, listed expiries 5 to 400 days). Prices come from the
  characteristic function in the form of Albrecher, Mayer, Schoutens and Tistaert (2007, "The Little Heston Trap"),
  integrated with Lewis's (2001) single-integral formula. The density of the price at each horizon is the Fourier
  inverse of the same function. Output: 5-95% price range and the odds of a ±10% move by horizon, against a bell curve
  with the same at-the-money volatility.
- **GARCH(1,1)**: maximum likelihood, normal shocks, demeaned daily log returns (last 5,000 bars). h(i) uses returns up
  to bar i − 1 only.
- **Jumps**: maximum likelihood of a normal day plus a Poisson number of normal jumps; a jump is at least 1.5 daily
  standard deviations wide.
- **OU**: least squares of x(t+1) on x(t), x = log level. Refused when the half-life exceeds half the history.

## Parameters
Heston bounds: κ 0.1 to 15, θ and v₀ 0.001 to 4, σ 0.05 to 10, ρ −0.98 to 0.98. A parameter resting on a bound is
reported (`at_limit`): the model is straining. Out-of-sample checks: parameters from the first 70% of the history,
forecasts every 21 bars (no overlap) over the last 30%.

## Pitfalls
- **Risk-neutral is not real-world.** Option-implied odds include an insurance premium: falls are overpriced. On the
  S&P 500 the VIX beat later realised volatility on 85% of days ([[VIX]]). Use the Heston range as a map of priced risk.
- **Heston misses the short end.** One-week smiles are steeper than any diffusion gives; that is what jumps (Bates) are
  for. The fit error was worst at the nearest expiry on all three surfaces (table below).
- **κ and θ trade off.** A fast pull to a high level and a slow pull to a higher one fit nearly as well: read √v₀, ρ
  and the ranges, not κ alone.
- **Daily data cannot separate jumps from stormy days.** The fit calls a fifth to over a third of days "jumps".
- **A good in-sample fit is not a forecast.** GARCH fits every asset and beat the naive forecast on one of five.
- A model's 5σ day is not the market's: the largest days cluster in crises.

## Data required
Option quotes (Deribit for BTC and ETH; Yahoo for the Nasdaq 100, 15 minutes delayed, US hours). Daily closes (Yahoo).
Cboe volatility indices (Yahoo).

## Evidence
- Heston, S. (1993), *Review of Financial Studies* 6(2). Closed-form characteristic function.
- Albrecher, Mayer, Schoutens, Tistaert (2007), "The Little Heston Trap", *Wilmott Magazine*, Jan 2007, 83-92.
  Checked: the second form of the characteristic function is stable for all parameters; the first breaks at long maturities.
- Lewis, A. (2001), "A Simple Option Formula for General Jump-Diffusion and other Exponential Lévy Processes"
  (working paper, SSRN 282110). Checked on the abstract only (unverified beyond it).
- Bollerslev (1986), *Journal of Econometrics* 31. Merton (1976), *Journal of Financial Economics* 3. Cox, Ingersoll,
  Ross (1985), *Econometrica* 53. Vasicek (1977). Bates (1996), *Review of Financial Studies* 9. Hagan et al. (2002),
  *Wilmott Magazine*. Dupire (1994), *Risk*. (Standard references, not re-read for this note: unverified.)
- Gatheral, Jaisson, Rosenbaum (2018), "Volatility is rough", *Quantitative Finance* 18(6), 933-949. Checked.

## Measured on Edgewise data (2026-11-26, quotes and closes to 25 Nov 2026)
**The code is right before the data is trusted** (`tests/test_quant_stochastic.py`): with vol of vol at its floor Heston
prices every strike at one volatility (20.00 ± 0.05); the Lewis price equals the payoff averaged over the Fourier
density to 2e-5; the density holds all the probability and prices the forward. A first version of the price integral
was wrong in the wings (it used an even grid that could not resolve the peak at zero); the check caught it.

**Heston on live option surfaces**, error in volatility points:

| Underlying | Heston | One flat vol per expiry | Worst expiry | ρ | Vol of vol σ | On a limit |
|---|---|---|---|---|---|---|
| BTC (Deribit, 97 points) | **0.97** | 7.40 | 9 days: 2.2 | −0.43 | 6.1 | κ |
| ETH (Deribit, 104 points) | **1.61** | 6.99 | 9 days: 3.8 | −0.30 | 7.0 | κ |
| Nasdaq 100 (Yahoo, 85 points) | **1.65** | 7.78 | 5 days: 4.5 | −0.66 | 3.6 | none |

BTC, 30 days: options price a 10% drop at 21% and a 10% rise at 23%; a bell curve with the same volatility says 25%
and 24%. Nasdaq 100, 30 days: 17% and 13% against 20% and 16%.

**GARCH(1,1), out-of-sample**: error in annualised volatility points, forecasting the next 21 sessions:

| Asset | GARCH | "Last 21 sessions repeat" | Implied index | Windows | Verdict |
|---|---|---|---|---|---|
| S&P 500 | 7.0 | **6.4** | VIX 6.8 | 71 | Simple rule closer |
| Nasdaq 100 | 7.9 | 7.7 | **VXN 7.2** | 71 | No gain |
| Bitcoin | 28.4 | **19.2** | none | 63 | GARCH clearly worse |
| Gold | **6.0** | 7.2 | none | 71 | GARCH closer |
| IHSG | 9.0 | 8.9 | none | 71 | No difference |

Persistence α + β is 0.97 to 0.99 everywhere (half-life 23 to 71 sessions). Bitcoin: parameters from 2014 to 2023 pull
every forecast towards a long-run 77%, far above the recent regime.

**Jumps, S&P 500** (5,000 days from 2007): jump days 76 a year, typical size ±1.9%, 72% of the variance; calm-day
volatility 10.2%. Days beyond 3σ a year: seen 4.3, jump model 5.1, bell curve 0.68. Beyond 5σ: seen 1.0, jump model
0.37, bell curve never. The same shape holds for Nasdaq 100, BTC, gold and IHSG.

**Mean reversion, out-of-sample** (error in index points, 21 sessions ahead):

| Index | Half-life | Long-run level | Pull to the mean | "Stays where it is" | Steps |
|---|---|---|---|---|---|
| VIX (from 1990) | 34 sessions | 18.3 | **5.5** | 6.2 | 132 |
| VXN (from 2001) | 58 sessions | 22.9 | **5.2** | 5.6 | 92 |
| VVIX (from 2007) | 13 sessions | 92.8 | 14.2 | **13.3** | 71 |

**Not tested:** whether the Heston range holds as a forecast (it needs a history of option surfaces; Edgewise keeps
none), intervals on the errors above, costs (nothing here trades), any trading rule built on these numbers.

## Used by
- Quant → Stochastic (`ui/src/quant/Stochastic.tsx`); the surface itself is Quant → Volatility (`VolDesk.tsx`).
- Desk tools `quant.option_implied` and `quant.vol_outlook` (risk-monitor, technicals): stops and size, never direction.
- [[Market Theories]] (ledger rows), [[Implied Volatility Skew]], [[Volatility Estimators]], [[VIX Term Structure]], [[Itô's Lemma]].

## Connections (2026-11-27)
- **GARCH on IDX:** [[2026-11-27 Time-series tests on IDX]] fits GARCH(1,1) to the IHSG. Calm-IHSG trend trades (annualised volatility under about 11.8%) earned less per trade, but dropping them cut total R, so it is a near miss and not a gate. Measured. Volatility clustering itself is the squared-return Ljung-Box result in [[Autocorrelation and Ljung-Box]].
- **Jumps and tails:** the jump fit sits beside [[Fat Tails and Jarque-Bera]]. IHSG excess kurtosis is 13.5 in [[2026-11-27 Time-series tests on IDX]].
- **OU and spreads:** the half-life machinery is shared with [[Cointegration and Pairs]] and needs [[Stationarity and Unit Roots]]. Latent-state versions: [[Kalman Filter for Trading]].
- **States:** [[Regime Switching Models]] and GARCH are two ways to capture changing volatility (hypothesis).
- **Sizing:** these models feed stops and size, so see [[Volatility Targeting and Managed Portfolios]].
- **Use:** sizing and risk bands, never direction. US and BTC (live option surfaces), IHSG (GARCH only). Measured: GARCH beat the simple rule only on gold; on IHSG no difference.
- **GARCH in depth (2026-12-05):** [[GARCH]] adds GJR leverage, Student-t shocks, standard errors, VaR backtests and a walk-forward score against EWMA. It scores the next-day variance (QLIKE), while the 21-day RMSE test above scores a month ahead with the older fit: the two can disagree, see [[2026-12-05 GARCH forecasts, measured]].
