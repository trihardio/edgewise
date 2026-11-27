---
type: concept
status: draft
family: Quant
aliases: ['Calculus', 'Greeks', 'Delta', 'Gamma', 'Theta', 'Kelly Criterion']
detector: none (figure code in scripts/concept_figures.py:greeks)
tags: [concept, quant, math, options]
source: claude
updated: 2026-11-24
---
# Calculus for Trading

## Definition
Calculus measures how one thing changes when another moves. In trading that means **sensitivities** (how much a
position's value moves when price, time or volatility moves) and **optimisation** (which bet size maximises growth).

## The pieces you use
**Derivatives as sensitivities** (option Greeks, for an option price C(S, t, σ)):
| Greek | Definition | Meaning |
|---|---|---|
| Δ delta | ∂C/∂S | shares that hedge one option; the slope of the price curve |
| Γ gamma | ∂²C/∂S² | how fast delta changes; the curvature |
| Θ theta | ∂C/∂t | value lost per day with nothing else moving |
| vega | ∂C/∂σ | value per 1 point of volatility |

Option delta is not the same thing as orderflow [[Delta]]; only the name is shared.

**Taylor expansion:** dC ≈ Δ·dS + ½·Γ·dS² + Θ·dt. The ½Γ dS² term is why an option holder profits from movement itself.
It is the bridge to [[Stochastic Calculus for Trading]].

**Logs and compounding:** d(ln S) = dS / S. Log returns add across time; simple returns compound.

**Optimisation (Kelly):** choose the fraction f that maximises expected log growth E[ln(1 + f·R)].
- A bet that wins b times the stake with probability p, else loses the stake: f* = p − (1 − p) / b.
- A continuous asset with excess drift μ and volatility σ: f* = μ / σ² (as leverage).
Example: p = 0.45, b = 2 gives f* = 0.45 − 0.55 / 2 = **0.175** (17.5% of equity at risk). Half Kelly = 8.75%. Edgewise
caps risk at `config/risk.yaml → risk_per_trade_pct` = **1.0%**: the hard limit wins. Kelly assumes you know p and b
exactly, and you never do.

## Objective detection rule
Not a pattern. Used inside sizing (`position-sizer`), option risk, and any parameter search.

## Measured (2026-11-24): one curve, three derivatives
Black-Scholes call, S = K = 100, r = 5%, σ = 20%, one year (the setup in Rassam's screenshots):
**C = 10.45, Δ = 0.637, Γ = 0.0188, Θ = −0.0176 a day, vega ≈ 0.375 per vol point.**

How good is the Taylor expansion?
| Move | True change in C | Δ only | Δ + ½Γ |
|---|---|---|---|
| 100 → 101 | 0.6461 | 0.6368 | 0.6462 |
| 100 → 105 | 3.4073 | 3.1842 | 3.4187 |
| 100 → 110 | 7.2124 | 6.3683 | 7.3064 |

Delta alone misses the curvature. Adding gamma is close for small moves and drifts on big ones, because gamma itself changes.

![[assets/concepts/call-greeks.png]]

## Pitfalls
Greeks are local: true for small moves, then they change (gamma changes delta, time changes everything). Kelly with
estimated inputs over-bets.

## Data required
None for the maths; option chains for real Greeks (Edgewise has no options data yet).

## Used by
- Trade Planner position-sizer (risk per trade, R multiples); future options work.

## Connections (2026-11-27)
- **Kelly:** the f* formulas here are the base of [[Kelly Criterion]]. The note's own warning is that estimated inputs over-bet, and `risk.yaml` caps risk per trade at 1.0%, which wins over Kelly.
- **Volatility sizing:** f* = mu / sigma^2 is a leverage rule that falls as volatility rises. That is the idea behind [[Volatility Targeting and Managed Portfolios]]. Whether it adds return is disputed (see [[Range Forecast]]); Edgewise claims better stops, not more return.
- **Estimation error:** mu is the hard input. [[Probability and Statistics for Trading]] shows BTC's mean day at t = 1.30 after nine years. Plugging that mu into Kelly would be mostly noise.
- **Use:** Kelly is a ceiling that can veto a large size, never a reason to size up. Any market. Status: the maths is checked (worked example); the sizing rule is not backtested in Edgewise.
