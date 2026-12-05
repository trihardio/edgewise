---
type: concept
status: draft
family: Quant
aliases: ['VaR', 'Value at Risk', 'Value-at-Risk', 'Expected Shortfall', 'ES', 'CVaR', 'Conditional Value at Risk', 'Tail VaR', 'Coherent risk measure']
detector: edgewise.backtest.metrics:stats (var95_pct, es975_pct, tail5_r)
tags: [concept, quant, risk, tails, backtest-metrics]
source: claude
updated: 2026-12-05
---
# Value at Risk and Expected Shortfall

## Definition
Both numbers answer "how bad can a bad period be?" They look at the loss distribution only, not at the cause.

Work with the **loss** L, which is the negative of the return, so a loss is a positive number. Let α be the
confidence level (0.95, 0.975, 0.99).

- **Value at Risk (VaR)** is the α-quantile of L: the loss that is exceeded with probability 1 − α.
  VaR(α) = the smallest x such that P(L ≤ x) ≥ α. "One-day 99% VaR of 3%" means a loss above 3% is expected on 1 day in
  100.
- **Expected shortfall (ES)**, also called CVaR or tail VaR, is the average loss on the days beyond VaR:
  ES(α) = E[L | L ≥ VaR(α)]. It looks inside the tail that VaR only marks the edge of.

**Sign conventions.** Textbooks that work with returns R write VaR(α) = −(the (1 − α) quantile of R). Regulators and
this note use positive losses. If the loss is normal with mean μ and standard deviation σ:

- VaR(α) = μ + σ x Φ⁻¹(α)
- ES(α) = μ + σ x φ(Φ⁻¹(α)) / (1 − α)

where Φ is the standard normal cumulative function and φ its density. If you start from returns with mean m, the loss
mean is μ = −m, so VaR = −m + σ x Φ⁻¹(α). Multipliers of σ for a normal loss with mean zero (computed for this note):

| α | VaR | ES |
|---|---|---|
| 95% | 1.645 σ | 2.063 σ |
| 97.5% | 1.960 σ | 2.338 σ |
| 99% | 2.326 σ | 2.665 σ |

Under a normal model, ES at 97.5% (2.338 σ) is almost the same as VaR at 99% (2.326 σ). With fat tails ES at 97.5% is
the larger: for a Student t with 4 degrees of freedom, scaled to unit standard deviation, it is 2.82 σ against 2.65 σ
(computed for this note).

**Why ES and not VaR.** Artzner, Delbaen, Eber and Heath (1999) list four properties a sensible risk measure should
have: monotonicity, translation invariance, positive homogeneity and **subadditivity** (the risk of a combined book is
no more than the sum of the parts). A measure with all four is **coherent**. VaR fails subadditivity. Example: two
independent bonds each lose 100 with probability 4%. Each has a 95% VaR of 0, because a loss happens on only 4% of
outcomes. Together a loss happens with probability 1 − 0.96² = 7.84%, so the 95% VaR of the pair is 100, more than
0 + 0. VaR can therefore say that diversifying raised the risk. ES is coherent (shown in later work by Acerbi and
Tasche, 2002: unverified here). VaR also says nothing about how large a loss beyond it is. ES does.

## Objective detection rule
Historical (no distribution assumed), on losses known up to the decision bar:
1. Take the last N one-bar losses (N of at least a few hundred).
2. VaR(α) = the α-quantile of those losses. ES(α) = the mean of the losses at or above that quantile.
3. Parametric: estimate μ and σ, then use the formulas above. For fat tails use a Student t with fitted degrees of
   freedom, or scale each past loss by the ratio of today's volatility to the volatility on its day (EWMA or GARCH, see
   [[Volatility Estimators]] and [[Stochastic Models]]) before taking the quantile.
4. A **breach** (exception) is a bar whose loss exceeds the VaR that was forecast before that bar.
5. h-day VaR is roughly sqrt(h) x one-day VaR only if returns are independent with constant volatility. Volatility
   clustering and fat tails break that.

## Parameters
Confidence level, horizon (one bar, 10 days), window length N, method (historical, parametric normal, Student t,
volatility-scaled historical), and for ES the tail fraction (2.5%, 5%).

## Variants and where schools disagree
- **Regulatory level.** Basel's Fundamental Review of the Trading Book (the BCBS standard "Minimum capital requirements
  for market risk", January 2019, now MAR in the Basel Framework) requires ES at the **97.5th percentile**, one-tailed
  (MAR33.3). The older rule used 99% VaR (from memory: unverified).
- **Elicitability.** Gneiting (2011) showed that ES cannot be scored directly the way a quantile can (as reported in
  summaries of Acerbi and Székely: unverified). Some conclude ES is harder to backtest. Acerbi and Székely (2014)
  reply that this does not stop backtesting and give three model-independent tests (the Risk article is behind a paywall:
  test details unverified). Basel keeps the exception count on VaR.
- **Backtesting VaR.** If the model is right, the number of breaches N in T bars is binomial with success probability
  1 − α. **Kupiec's** proportion-of-failures test compares N / T with 1 − α with a likelihood ratio (chi-square, 1
  degree of freedom). It ignores whether breaches cluster. A test of independence is the usual second step
  (Christoffersen, 1998: unverified). Example: 250 days at 99% expects 2.5 breaches.
- **Basel's desk-level backtest (MAR32.18-19):** compare each desk's one-day VaR at the 97.5th and the 99th percentile
  with at least a year of P&L. More than 12 exceptions at 99% or 30 at 97.5% in the last 12 months sends the desk to
  the standardised approach.
- **Backtesting ES** is harder because ES depends on a few points: 250 days at 97.5% leave about 6 tail observations.

## Pitfalls
- **A normal VaR is too small in the tails.** BTC's daily returns have excess kurtosis 16.0: 19 days beyond 4σ where a
  normal curve expects 0.21 ([[Quant]], measured facts, `scripts/concept_figures.py`). The IHSG has excess kurtosis
  13.5 ([[2026-11-27 Time-series tests on IDX]]). [[Fat Tails and Jarque-Bera]] says use historical simulation or a
  fitted Student t.
- **History is slow.** A quantile of a calm year is small. After volatility jumps, the number is too low until the
  window turns over. Volatility scaling reduces this.
- **Few tail points.** A 99% VaR from 250 days rests on 2 or 3 observations. Do not read a small change as news.
- **Flat bars.** On a strategy's equity curve a bar without a position returns 0. A strategy with low exposure has a
  small 95% VaR for that reason, not because it is safe.
- **Overlapping horizons** (10-day losses taken every day) are autocorrelated. Confidence intervals built as if they
  were independent are too narrow.
- **VaR does not add up** across books and is not subadditive. Use a covariance model or simulate the combined book
  ([[Linear Algebra for Trading]]).
- **The data hides the next crash.** Both numbers describe the sample. Add stress tests.

## Data required
A return or P&L series at the decision frequency (daily closes for portfolio VaR, the account's bar equity for a
backtest), long enough for the tail (at least 250 bars, more for 99%), and a volatility estimate if scaling.

## In Lemma
**Shown:** Quant → Risk (round 9), for any Quant asset or IDX stock, from `src/edgewise/quant/risk.py`.

Added to backtest metrics on 2026-12-05, see [[2026-12-05 Quant concepts round 9]]. In `src/edgewise/backtest/metrics.py`
(`stats`), shown in the backtest report and in the Tests view:
- `var95_pct` ("VaR 95%, one bar"): the 5% quantile of the account's one-bar returns, historical, shown as a positive
  loss.
- `es975_pct` ("Expected shortfall 97.5%, one bar"): the mean of the bars at or below the 2.5% quantile.
- `tail5_r` (also added 2026-12-05): the mean R of the worst 5% of trades. It is an expected shortfall per trade, in R.
- The tests are in `tests/test_metrics_tail.py`.

Read them with care:
- The two figures use different levels (95% and 97.5%). A 99% VaR is not computed.
- "One bar" means one bar of the strategy's timeframe, so a daily-bar test and a 4-hour test give figures that cannot
  be compared.
- Bars with no open position return 0, so compare the figure with `exposure_pct`.
- They are reports. `config/risk.yaml → backtest_gates` has no VaR or ES gate. The gates that bound losses are the
  maximum drawdown and the Monte Carlo 95th percentile drawdown ([[Maximum Drawdown and Time Under Water]]).

## Sources (checked 2026-12-05)
- Artzner, P., Delbaen, F., Eber, J.-M. and Heath, D. (1999). Coherent Measures of Risk. *Mathematical Finance* 9(3),
  203-228. https://econpapers.repec.org/RePEc:bla:mathfi:v:9:y:1999:i:3:p:203-228 (abstract read).
- Basel Committee on Banking Supervision, Minimum capital requirements for market risk (January 2019, revised
  February 2019): https://www.bis.org/bcbs/publ/d457.htm. The rules were read in the Basel Framework, standard MAR
  (generated 2026-12-05): https://www.bis.org/committees/bcbs/basel-framework/MAR/standard.pdf, text of MAR33.3 (ES at
  the 97.5th percentile) and MAR32.18-19 (backtesting thresholds). Chapter page: https://www.bis.org/basel_framework/chapter/MAR/33.htm
- Kupiec, P. H. (1995). Techniques for Verifying the Accuracy of Risk Measurement Models. Federal Reserve Board FEDS
  Working Paper 95-24: https://econpapers.repec.org/RePEc:fip:fedgfe:95-24. The *Journal of Derivatives* 3(2), 73-84
  version is the usual citation (unverified).
- Acerbi, C. and Székely, B. (2014). Back-testing Expected Shortfall. *Risk*, December 2014.
  https://www.risk.net/risk-management/2381658/back-testing-expected-shortfall (summary page and MSCI working paper
  listing seen, not the test formulas). MSCI copy: https://www.msci.com/documents/1296102/1636401/risk1214msci.pdf

## Links
[[Fat Tails and Jarque-Bera]] · [[Maximum Drawdown and Time Under Water]] · [[Volatility Estimators]] ·
[[Stochastic Models]] · [[Probability and Statistics for Trading]] · [[Linear Algebra for Trading]] ·
[[Kelly Criterion]] · [[Volatility Targeting and Managed Portfolios]] · [[Time-Series Tests for Trading]] · [[Quant]]
