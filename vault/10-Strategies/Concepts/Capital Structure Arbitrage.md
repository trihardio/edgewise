---
type: concept
status: draft
family: Quant
aliases: ['Cap structure arb', 'Debt-equity arbitrage', 'Credit-equity arbitrage', 'Merton structural model', 'Structural credit model']
tags: [concept, quant, arbitrage, credit, equity, merton, cds]
source: claude
updated: 2026-12-05
---
# Capital Structure Arbitrage

## Definition
A firm's stock and its debt are claims on the same assets, so their prices should agree. **Capital structure
arbitrage** looks for a gap between the credit market (a bond or a credit default swap, CDS) and the equity market, and
trades the gap with both legs on. It is also called credit arbitrage or debt-equity arbitrage.

**The link: Merton's model (1974).** Let V be the value of the firm's assets, D the face value of a zero-coupon debt
due at time T, r the risk-free rate and sigma_V the volatility of V. Equity is a call option on the assets with strike
D. Debt is the assets minus that call (equivalently, risk-free debt minus a put on the assets).

- Equity: E = V x N(d1) − D x exp(−rT) x N(d2)
- d1 = (ln(V / D) + (r + sigma_V^2 / 2) x T) / (sigma_V x sqrt(T)), d2 = d1 − sigma_V x sqrt(T)
- Risk-neutral probability of default at T: N(−d2)
- Debt: B = V − E. Its yield y solves B = D x exp(−yT). The credit spread is y − r.
- Equity volatility: sigma_E = N(d1) x (V / E) x sigma_V. This lets a trader back V and sigma_V out of the stock price
  and the stock's volatility.

So an equity price and its volatility imply a credit spread. If the CDS spread differs from that implied spread, there
is a trade.

**The trade (a reasoning step, not a measured result).** If the CDS spread is wide against the equity-implied spread,
the credit looks cheap. Sell protection (long the credit) and short stock as a hedge: if the firm weakens, the credit
loses and the short stock gains. The reverse sits on the other side: credit rich, buy protection and buy stock.

## Objective detection rule
At each close, using inputs known at that time:
1. Take the stock price, the firm's debt from its latest filing (known after the filing date, not the period end), a
   volatility estimate for the equity and the risk-free rate.
2. Solve the Merton relations for V and sigma_V. Compute the model spread for the CDS tenor. Practitioners often use
   a simpler model with a barrier, such as CreditGrades, which is the model used by Yu (2006).
3. Compute the gap between the market CDS spread and the model spread, standardised by its own history.
4. Enter (long credit, short stock, or the reverse) when the gap exceeds a threshold set before testing. Exit when it
   closes, at a stop on the gap, or at a time limit.
5. Hedge ratio: the model's sensitivity of the CDS to the stock. Re-hedge on a fixed band.

## Parameters
The debt measure (which liabilities count and at what maturity), the volatility input, the model (Merton, CreditGrades,
other), the gap threshold, the stop, the hedge band and the holding limit.

## Variants and where schools disagree
- **Structural against reduced form.** Merton-type models tie default to the firm's assets. Reduced-form models treat
  default as a random event with an intensity and need no balance sheet. Traders use either.
- **Model gaps against statistical gaps.** Trade the gap to a model, or trade the historical relation between CDS and
  stock without a model (closer to [[Statistical Arbitrage]]).
- **The spread is more than default risk.** Collin-Dufresne, Goldstein and Martin (2001) find that variables that
  should drive credit spread changes in theory explain only a small part of them. The residuals share one common factor
  that they attribute to local supply and demand shocks. That is evidence for a model gap that may not close, and also
  for a premium that arbitrage capital can earn.
- **Profitability.** Yu (2006) tests a convergence strategy on 135,759 daily CDS spreads for 261 North American
  obligors, using CreditGrades. At the level of single trades large losses can occur because the CDS spread and the
  stock are not highly correlated. An equally weighted portfolio of all trades had Sharpe ratios like those of other
  fixed-income arbitrage strategies and hedge fund benchmarks (abstract).
- **Part of a family.** Duarte, Longstaff and Yu (2007) study five fixed-income arbitrage strategies: swap spread,
  yield curve, mortgage, volatility and capital structure arbitrage. They conclude that strategies needing more
  intellectual capital tend to earn significant alphas after controlling for bond and equity market risk, and many have
  positively skewed returns. That is a result for the family, so read their paper for the capital structure strategy
  alone before quoting a figure.

## Pitfalls
- **Model risk.** The model spread depends on the debt measure and on volatility, both estimated with error. A "gap"
  may be a model error.
- **Basis and liquidity.** A CDS and a bond of the same firm can differ for reasons that have nothing to do with the
  stock (funding, supply, contract terms).
- **Correlation breaks.** The hedge fails exactly when a firm jumps to default or is bought out.
- **Stale or indicative CDS quotes.** Most CDS trade over the counter.
- **Lookahead.** Balance-sheet data is known only after the filing date. Using the period-end date is lookahead.
- **Crowding.** Hedge funds and bank desks adopted the trade widely (Yu, 2006, introduction).

## Data required
CDS or bond spreads (dealer data, not free), equity prices and volatility, balance-sheet debt with filing dates,
risk-free curve, and stock borrow cost.

## In Lemma
**Shown:** Quant → Arbitrage (round 9, [[2026-12-05 Quant concepts round 9]]): Moody's Baa minus the 10-year Treasury
(FRED BAA10Y) since 1986 against the S&P 500, weekly. The index moves first and the spread follows (correlation −0.19
when the index moved a week earlier; −0.00 to +0.06 when the spread moved first, band ±0.04).

Context only. No free CDS or bond price history exists for IDX stocks or crypto tokens, so no test is possible and
nothing is built. The balance-sheet side exists for the stock analysis tab: [[Balance Sheet Stress]] computes
liabilities against market value and an Altman Z'' score from filings. Those are descriptive reads and are untested
against returns. Merton's equity-as-an-option idea also underlies [[Stochastic Models]] and the option tools.

## Sources (checked 2026-12-05, abstracts and bibliographic records only)
- Merton, R. C. (1974). On the Pricing of Corporate Debt: The Risk Structure of Interest Rates. *Journal of Finance*
  29(2), 449-470. https://econpapers.repec.org/RePEc:bla:jfinan:v:29:y:1974:i:2:p:449-70 (the formulas above are the
  standard Black-Scholes-Merton results, not re-derived from the paper).
- Yu, F. (2006). How Profitable Is Capital Structure Arbitrage? *Financial Analysts Journal* 62(5), 47-62.
  https://ideas.repec.org/a/taf/ufajxx/v62y2006i5p47-62.html
- Duarte, J., Longstaff, F. A. and Yu, F. (2007). Risk and Return in Fixed-Income Arbitrage: Nickels in Front of a
  Steamroller? *Review of Financial Studies* 20(3), 769-811. https://ideas.repec.org/a/oup/rfinst/v20y2007i3p769-811..html
  (full text opened: the five strategies, including capital structure arbitrage, are listed in the introduction; the
  strategy-level figures were not read).
- Collin-Dufresne, P., Goldstein, R. S. and Martin, J. S. (2001). The Determinants of Credit Spread Changes. *Journal of
  Finance* 56(6), 2177-2207. https://econpapers.repec.org/RePEc:bla:jfinan:v:56:y:2001:i:6:p:2177-2207

## Links
[[Statistical Arbitrage]] · [[Convertible Arbitrage]] · [[Volatility Arbitrage]] · [[Merger Arbitrage]] ·
[[Balance Sheet Stress]] · [[Stochastic Models]] · [[Itô's Lemma]] · [[Liquidity and Credit]] · [[Quant]]
