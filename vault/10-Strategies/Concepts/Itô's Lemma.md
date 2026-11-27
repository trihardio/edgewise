---
type: concept
status: draft
family: Quant
aliases: ["Ito's Lemma", "Itô's formula", "Ito formula", "Stochastic chain rule", "Log contract", "Variance swap replication"]
detector: none (used by edgewise.quant.vix, edgewise.quant.gex)
tags: [concept, quant, math, options, volatility]
source: claude
updated: 2026-11-25
---
# Itô's Lemma

## Definition
The chain rule for a function of a random process. For a price that follows dX = μ dt + σ dB (B a Brownian motion)
and any twice-differentiable f(t, x):

  **df = (∂f/∂t + μ ∂f/∂x + ½σ² ∂²f/∂x²) dt + σ ∂f/∂x dB**

Ordinary calculus would stop at the first two terms. The extra **½σ² f''** exists because a random path moves about √dt
in time dt, so (dB)² = dt does not vanish (quadratic variation). The multiplication rules behind it: dt·dt = 0,
dt·dB = 0, dB·dB = dt. (Wikipedia, "Itô's lemma", read 2026-11-25; Itô 1951.) Basics and Black–Scholes are in
[[Stochastic Calculus for Trading]]; this note is the full statement and how Edgewise uses it.

## The full statement (forms you will meet)
| Form | Formula | Use |
|---|---|---|
| 1-D | as above | one price |
| Many prices, dX = μ dt + G dB | df = (f_t + ∇fᵀμ + ½ Tr[Gᵀ H G]) dt + ∇fᵀ G dB (H = Hessian) | portfolios, spreads, [[Pairs Trading]] |
| Product rule | d(XY) = X dY + Y dX + **dX dY** | P&L of position × price; the dX dY term is covariance |
| Stochastic exponential | dY = Y dX ⇒ Y = exp(X − X₀ − ½[X]) | compounding a return stream |
| With jumps (intensity h) | dg = (g_t + μ g_S + ½σ² g_SS + h ∫Δg η dΔg) dt + g_S σ dW + dJ | crashes, liquidation cascades, crypto gaps |
| Semimartingale (general) | adds Σ (Δf − f′ΔX − ½f″ΔX²) over every jump | when prices gap, the ½f″ term is no longer the whole correction |

Intuition: a convex function of a noisy input gains on average (Jensen). The ½σ² f'' term is that gain or loss per unit
time. Convex (f'' > 0, like an option) earns it; concave (like ln S) pays it.

## Five applications, each measured
1. **Volatility drag.** f = ln S gives d ln S = (μ − ½σ²) dt + σ dB. The median path grows at μ − ½σ², not μ.
   S&P 500 daily 1927–2026: mean simple minus mean log return = 0.0064%/day, ½σ² = 0.0064%/day (exact match).
   BTC 2017–2026: 0.0613% vs 0.0619% ([[Stochastic Calculus for Trading]]).
2. **Leveraged products decay.** A k× daily-rebalanced fund grows at kμ − ½k²σ², i.e. ½(k² − k)σ² a year *below*
   k times the index's own log growth. TQQQ vs 3×QQQ, 2010-02 → 2026-11 (QQQ vol 20.8%): Itô predicts **13.0%/yr** of
   decay; the actual gap was **18.3%/yr**. The rest (~5%) is fees and the cost of borrowing the extra 2× exposure.
   At today's VXN (36.4) the same formula gives ½·6·0.364² ≈ **40%/yr** of drag: holding 3× products through a high-vol
   regime is a structural loser even if the index ends flat.
3. **Expected move bands.** Variance adds with time, so a 1-σ move over N trading days is S × IV × √(N/252).
   From the VIX: 1-day S&P move = VIX/√252 (Cboe's own convention). Measured 1990–2026: **82%** of next-day moves fell
   inside that band (a normal curve gives 68%) and 98.4% inside 2× (normal 95.4%). The VIX overstates the typical day
   because it carries a risk premium (see [[VIX]]).
4. **The VIX formula *is* Itô's lemma.** Apply it to ln S and integrate:
   ½∫σ² dt = ∫dS/S − ln(S_T/S₀). The first term is a continuously rebalanced futures position (worth rT under
   risk-neutral pricing); the second is a **log contract**, and any payoff can be replicated by a strip of options
   weighted 1/K²:
   −ln(S_T/F) = −(S_T − F)/F + ∫₀^F Put(K)/K² dK + ∫_F^∞ Call(K)/K² dK.
   Discretise and you get Cboe's formula exactly: σ² = (2/T) Σ (ΔK/K²) e^{RT} Q(K) − (1/T)(F/K₀ − 1)² (the last term
   fixes K₀ ≠ F). So VIX² is the market price of the S&P's 30-day *variance*, not of volatility, and the 1/K² weight is
   why far out-of-the-money puts (the skew) can move the VIX so much ([[VIX Decomposition]]).
   *Caveat from the jump form:* with jumps, the log contract and realised variance differ, so VIX² ≠ expected realised
   variance exactly; the gap is a jump-risk premium.
5. **Delta-hedged option P&L and dealer hedging (the formula from Rassam's screenshots, strengthened).**
   For an option V(S, t) hedged with Δ = V_S, Itô gives over dt:
   **dΠ = ½ Γ S² (σ²_realised − σ²_implied) dt** for the option holder (sign flips for the seller).
   - Weight ½ΓS² ("dollar gamma") is largest at the strike and near expiry (Γ_ATM ≈ φ(0)/(Sσ√T), ∝ 1/√T: the
     "gamma vs asset price and time" 3-D plot). P&L is path-dependent: realised vol that happens far from the strike
     barely counts.
   - For the S&P, σ_implied ≈ VIX/100. Measured: the VIX beat the next 21 sessions' realised vol on **85%** of days,
     by **4.0 vol points** on average (variance gap 0.011 per year). That is the premium short-gamma sellers earn and
     the reason most long-option holders lose slowly.
   - Summed over every dealer book, ΓS² × open interest is **[[Gamma Exposure (GEX)]]**: long-gamma dealers rebalance
     against the move (dampening it), short-gamma dealers with it (amplifying it). The hedge trade for a move dS is
     −Γ·dS shares per option.
   - Discrete hedging adds noise around the mean; jumps add a term the ½Γ(dS)² approximation misses (a 10% gap is not
     "small dS").

## Objective detection rule
Not a signal. It is the maths behind `edgewise.quant.vix` (implied moves, variance premium) and
`edgewise.quant.gex` (Black–Scholes gamma per contract), and behind any Monte Carlo that simulates log prices.

## Parameters
σ (volatility: realised, implied or VIX/100), horizon in years (252 trading or 365 calendar days; Cboe's 1-day uses
√252, VIX's own 30-day window uses calendar minutes / 525,600), leverage k for fund decay.

## Variants and where schools disagree
- **Itô vs Stratonovich integral:** Stratonovich keeps the ordinary chain rule but loses the martingale property.
  Finance uses Itô because a trader cannot see the end of the interval when rebalancing.
- **Föllmer (1981):** the formula holds pathwise, without probability, for any path with finite quadratic variation,
  so it applies to actual price data, not only to a model.
- **Rough volatility** (Cont & Perkowski higher-order Itô; Wikipedia): when quadratic variation is not the right
  roughness measure, higher-order terms appear. Research topic, not used here.

## Pitfalls
- Constant σ is wrong. Vol clusters (the VIX half-life is ~34 sessions) and crashes are jumps, which the ½σ²
  correction does not cover.
- √T scaling assumes independent returns; trending or mean-reverting markets break it at longer horizons.
- Mixing 252 and 365 conventions silently changes every band by √(365/252) ≈ 1.20.

## Data required
Prices (any market); option chains for implied vol and gamma; the VIX family for the S&P.

## Used by
- [[VIX]], [[Gamma Exposure (GEX)]], [[VIX Decomposition]], [[Volatility Estimators]], Monte Carlo in the Strategy
  Tester, Quant → Volatility tab.

## Sources
Wikipedia "Itô's lemma" (read 2026-11-25); Cboe VIX methodology white paper (2025 edition, read 2026-11-25);
Cboe "The VIX Index Decomposition" (E. Tom, 2025-08-01); measurements: Yahoo daily closes, run 2026-11-25.

## Connections (2026-11-27)
- **Volatility drag and sizing:** the leveraged-fund decay and -sigma^2/2 drag are the case for [[Volatility Targeting and Managed Portfolios]]. Log growth is also what [[Kelly Criterion]] maximises.
- **Square-root-of-time scaling:** the pitfall that sqrt(T) needs independent returns is tested with [[Variance Ratio and Hurst]]. In [[2026-11-27 Time-series tests on IDX]], variance ratios say random walk for most liquid IDX stocks and the IHSG, so the scaling is acceptable there. Stale illiquid stocks are the exception.
- **Constant sigma is wrong:** volatility clusters ([[Autocorrelation and Ljung-Box]]). On volatility-scaled returns the IDX autocorrelation mostly disappears.
- **Jumps and tails:** the jump form is needed because returns are fat-tailed. See [[Fat Tails and Jarque-Bera]].
- **Use:** maths behind vol bands, drag and GEX, not a signal. A band from IV x sqrt(N/252) can veto a target that sits outside a plausible move. US measured (82% of days inside VIX/sqrt(252)); IDX has no vol index here.
