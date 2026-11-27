---
type: concept
status: draft
family: Quant
aliases: ['Kelly', 'Kelly bet', 'Fractional Kelly', 'Half Kelly', 'Optimal f', 'Log-optimal growth']
detector: not built (reference only; sizing is config/risk.yaml risk_per_trade_pct)
tags: [concept, quant, sizing, risk]
source: claude
updated: 2026-11-27
---
# Kelly Criterion

## Definition
The bet size that maximises the long-run growth rate of capital, which means maximising expected log wealth. A short intro is
in [[Calculus for Trading]]; this note adds the evidence and the link to Edgewise's hard limits.

**One bet, win probability p, loss probability q = 1 - p, win pays b times the amount risked:**

$$f^{*} = p - \frac{q}{b} = \frac{bp - q}{b}$$

For a trade stopped out at -1R and paid +bR on a win, f* is the fraction of equity to **risk** per trade. **Continuous
approximation** (a return stream with mean excess return μ and variance σ², log-normal):

$$f^{*} = \frac{\mu}{\sigma^{2}}$$

Example from the existing note: p = 0.45, b = 2 gives f* = 0.45 - 0.55/2 = 0.175, so 17.5% of equity at risk per trade. Half Kelly is
8.75%. In Edgewise, the hard limit is 1.0%.

## Why it should work
- **Maths, not psychology.** If you reinvest, wealth multiplies, and the growth rate is the mean of log returns. Bet too small and you
  grow slowly. Bet too big and volatility drag eats the gain. Kelly sits at the peak of the curve.
- **Beyond the peak it falls fast.** In the continuous approximation the growth rate is $g(f) = f\mu - f^{2}\sigma^{2}/2$. At
  f = 2f* growth is **zero**; above that it is negative. Half Kelly keeps three quarters of the maximum growth ($g(f^*/2) = \tfrac{3}{4}g(f^*)$)
  for half the volatility. That is the maths behind "fractional Kelly".
- **Estimation error is the real reason to cut.** The formula needs the true p and b. A backtest gives estimates, and the best
  strategy out of many is the one with the most lucky error ([[Deflated Sharpe Ratio and Backtest Overfitting]]). If the true edge is half the
  estimated one, a "full Kelly" bet is really 2x Kelly: growth zero. Over-betting costs more than under-betting.

## Evidence in the literature
- Kelly (1956), "A New Interpretation of Information Rate", *Bell System Technical Journal* 35(4), 917-926. Cited from memory: my
  search did not return the paper, so volume and pages are unverified.
- Thorp (2006), "The Kelly Criterion in Blackjack, Sports Betting, and the Stock Market", chapter 9 of an Elsevier volume
  (2006) edited by Zenios and Ziemba. Thorp applied it first to blackjack and has a section "The case for fractional Kelly".
- MacLean, Thorp and Ziemba, "Good and bad properties of the Kelly criterion": Kelly maximises long-run growth but is relatively
  risky in the short term. Fractional Kelly is a blend of Kelly and cash, with smoother wealth paths and generally less final wealth.
- Baker and McHale (2013), *Decision Analysis* 10(3), 189-199: plugging sample estimates into Kelly gives worse out-of-sample
  than in-sample performance; shrinking the bet toward zero improves on raw Kelly in simulation and tennis betting data.
- Samuelson's objections to Kelly are covered in Ziemba (2016); not read.
- Decay: not a return predictor, so McLean and Pontiff (2016; about 32%) does not apply.

## Emerging markets / Indonesia evidence
None found. Kelly is a sizing rule, not a market effect. What carries over to IDX is the input: IDX results have fat tails, low win rates
(about 32% for the 52-Week family, [[IDX 52-Week High Hold]]) and winners carried by a few big trades, so p and b are noisy.

## How it backs a confluence in Edgewise
It does not back an entry. It backs a **size** statement: given a measured expectancy, how much risk is sensible?
- A strategy that just passes the gate (`min_expectancy_r: 0.15`) has a small edge. With 1R risk and, say, p = 0.33, b = 2.2 the expectancy is
  0.33 x 2.2 - 0.67 = +0.056R, so full Kelly would be 0.056/2.2 = 2.5% of equity at risk. That is the gross number before
  estimation error, costs and the drawdown limit. A quarter of that is about 0.6%.
- The 1.0% risk per trade in `config/risk.yaml` is therefore **not** timid for a marginal strategy. It is already close to or above a
  sensible fraction of the Kelly number for marginal edges. Do not raise it because a backtest looks good. Edgewise agents cannot
  override `risk_per_trade_pct` (a hard limit enforced in code by `risk.check`); only Rassam can change `config/risk.yaml`.
Sensible use: report a Kelly estimate with an error band in a validator note, then cap at the lower of Kelly/4 and the file limit.

## In Edgewise
- Function: not built. Sizing code is `portfolio/risk.py` and `config/risk.yaml` (`risk_per_trade_pct: 1.0`,
  `max_open_risk_pct: 5.0`, `max_position_pct: 20.0`).
- Who reads it: trade-planner position-sizer (explain why risk stays at or below the limit), backtest validator (report the
  Kelly figure with a confidence interval from [[Probability and Statistics for Trading]]'s bootstrap), strategy-lab edge-critic
  (a "high Kelly" claim on a thin sample is a warning sign), research technicals not needed.

## Sources
- Thorp chapter: https://www.Gwern.net/doc/statistics/decision/2006-thorp.pdf (checked 2026-11-27)
- MacLean, Thorp, Ziemba: https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf ; https://www.maths.ed.ac.uk/mckinnon/blackouts/StochOptFinanceAndEnergySpringer/Chap1_KellyZiemba.pdf (checked 2026-11-27)
- Baker and McHale 2013: https://econpapers.repec.org/RePEc:inm:ordeca:v:10:y:2013:i:3:p:189-199 (checked 2026-11-27)
- Kelly 1956: https://www.wikipedia.org/wiki/Kelly_criterion (background only; the paper itself was not retrieved; checked 2026-11-27)
- `config/risk.yaml` (read 2026-11-27)
