---
type: concept
status: draft
family: Quant
aliases: ['Volatility targeting', 'Volatility-managed portfolios', 'Inverse-variance scaling', 'Risk parity sizing', 'Moreira-Muir']
detector: DSL volatility estimators (`yz_vol`, `gkyz_vol`, `hist_vol`, `atr`); `portfolio/risk.py: range_size`; ATR-based stops
tags: [concept, quant, sizing, volatility, risk]
source: claude
updated: 2026-11-27
---
# Volatility Targeting and Managed Portfolios

## Definition
Scale the position so that the portfolio's risk stays the same, instead of its money. When volatility is high, hold less. When it is
low, hold more. Moreira and Muir (2017) scale each month's return by the inverse of last month's realised variance:

$$r^{managed}_{t+1} = \frac{c}{\hat\sigma^{2}_{t}}\; r_{t+1} \qquad \text{or, to a volatility target: } w_t = \frac{\sigma_{\text{target}}}{\hat\sigma_t}$$

where $\hat\sigma^2_t$ is realised variance over the prior month and $c$ sets the average exposure.

## Why it should work
- **Volatility clusters.** A calm day tends to follow a calm day, a wild day a wild day. That is a positive autocorrelation in
  **squared** returns, which [[Autocorrelation and Ljung-Box]] can test, and which ARCH/GARCH models capture (Engle 1982,
  *Econometrica* 50(4), 987-1007; Bollerslev 1986, *Journal of Econometrics* 31(3), 307-327; see [[Stochastic Models]]). So last
  month's variance forecasts next month's variance well.
- **Returns do not rise as much as risk.** If expected return is not higher when volatility is high, cutting size in
  high-volatility times raises return per unit of risk. This is the Moreira-Muir argument. It is empirical, and debated.
- **Behavioural?** Not needed. It is a sizing rule that exploits a forecastable risk, not a mispricing story.

## Evidence in the literature
- Moreira and Muir (2017), *Journal of Finance* 72(4), 1611-1644. Volatility-managed versions of the market, value, momentum,
  profitability, return-on-equity, investment and betting-against-beta factors, and the currency carry trade, show large alphas. For
  the market portfolio a search summary reports an annualised alpha of 4.9% (summary; I did not read the tables).
- Cederburg, O'Doherty, Wang and Yan (2020), *Journal of Financial Economics* 138(1), 95-117. 103 equity strategies tested in real time.
  Volatility-managed versions do **not** reliably beat the originals: they came out ahead in 53 of the 103 comparisons, per a
  review of the paper. The authors blame unstable spanning regressions. Alphas in-sample are still positive.
- Reading of the two: the risk-reduction part (smaller drawdowns when volatility spikes) is the robust part; the extra return is
  not.
- **Decay.** McLean and Pontiff (2016, *Journal of Finance* 71(1), 5-32): about 32% lower bound across 97 predictors
  (excerpt only). This paper is about a sizing rule, not a return predictor, so the number may not apply.

## Emerging markets / Indonesia evidence
None found for volatility-managed portfolios on IDX. Volatility clustering itself is documented in Indonesian equities
through GARCH studies (for example Markov-switching GARCH on IHSG and LQ45), which is what the rule needs, but I found no study
of the scaling rule on IDX.

## How it backs a confluence in Edgewise
Not an entry confluence, a **sizing** rule. Two readings:
- **Already built in, in effect.** `config/risk.yaml` risks 1.0% of equity per trade, and stops sit at multiples of ATR. With a fixed
  risk and a stop at a multiple of ATR, the position size is proportional to 1/ATR, so every trade is volatility-scaled by construction. The
  idea adds little beyond this at the **trade** level.
- **Not built in: portfolio level.** Scale total exposure by the market's recent volatility. Hypothesis: when the stock's own 20-day
  volatility is in the top quintile of its own year (`pct_rank(yz_vol(20,252),250) > 80`), cut new-trade risk
  below 1% (for example to 0.5%). An IHSG-level version needs an index series in the DSL, which does not exist (no `ix_*` functions). The existing 5% cap on open risk and the daily-loss limit (`max_open_risk_pct`,
  `max_daily_loss_pct`) already stop the worst, so the gain is likely modest.
Caution: `config/risk.yaml` holds hard limits that agents cannot override. A lower risk than 1% is allowed (it is below the cap); a
higher one is not.

## In Edgewise
- Function: DSL volatility estimators ([[Volatility Estimators]]), [[Range Forecast]] (`portfolio/risk.py: range_size`), ATR stops.
  No vol-target scaler is built.
- Who reads it: trade-planner position-sizer (size from stop distance and recent volatility), backtest validator (drawdown
  under volatility spikes, Monte Carlo), research technicals (volatility regime), strategy-lab designer.
- Measured on IDX: see [[2026-11-27 Quant anomalies on IDX]]

## Sources
- Moreira and Muir 2017: https://www.nber.org/papers/w22208 ; https://amoreira2.github.io/alan-moreira.github.io/VolPortfolios_published.pdf (checked 2026-11-27)
- Cederburg et al. 2020: https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:1:p:95-117 ; https://www.lehigh.edu/~xuy219/research/COWY.pdf ; review https://alphaarchitect.com/the-performance-of-volatility-managed-portfolios/ (checked 2026-11-27)
- Engle 1982 / Bollerslev 1986 citations: https://ideas.repec.org/a/eee/econom/v31y1986i3p307-327.html ; https://scholars.duke.edu/publication/1227936 (checked 2026-11-27)
- McLean and Pontiff 2016: https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 (checked 2026-11-27)
- `config/risk.yaml` (read 2026-11-27)
