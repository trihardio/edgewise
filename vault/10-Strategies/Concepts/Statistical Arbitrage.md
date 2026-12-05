---
type: concept
status: draft
family: Quant
aliases: ['Stat Arb', 'StatArb', 'Residual statistical arbitrage', 'Avellaneda-Lee', 's-score']
tags: [concept, quant, arbitrage, mean-reversion, market-neutral, hub]
source: claude
updated: 2026-12-05
---
# Statistical Arbitrage

## Definition
**Statistical arbitrage** (stat arb) is a family of market-neutral trades. Each one bets that a mispricing between
related assets will shrink. Positions are many, small and hedged, so the result rests on a statistical edge repeated
many times and not on one forecast. It is not arbitrage in the textbook sense: a loss is possible on every trade.

This note is the hub. The simplest case, a pair of cointegrated assets, is in [[Cointegration and Pairs]]. This note
adds the residual approach of Avellaneda and Lee (2010), which scales to hundreds of stocks.

**Residual stat arb.** Regress each stock's return on common factors F (the first principal components of the return
covariance matrix, or sector ETFs):

R(i, t) = a(i) + sum over j of b(i, j) x F(j, t) + e(i, t)

The part left over, e(i, t), is the stock's move that the factors do not explain. Its running sum X(i, t) is the
**residual**. The model says X mean-reverts like an Ornstein-Uhlenbeck process (see [[Stochastic Models]]):

dX = kappa (m − X) dt + sigma dW

Its equilibrium standard deviation is sigma_eq = sigma / sqrt(2 kappa). The **s-score** is

s = (X − m) / sigma_eq

It measures how far the residual is from equilibrium, in standard deviations.

## Objective detection rule
At each close, using only the 60 trading days before it (Avellaneda and Lee's window, about one earnings cycle):
1. Fit the factor regression. Take the residuals and sum them to X.
2. Fit X(t+1) = a + b X(t) + noise by least squares, with b between 0 and 1. Then kappa = −ln(b) x periods per year,
   m = a / (1 − b) and sigma_eq = sqrt(var(noise) / (1 − b^2)). Refuse the stock if b is outside (0, 1) or the
   half-life ln 0.5 / ln b is long against the holding limit (the same checks as in [[Cointegration and Pairs]]).
3. Signal (thresholds from the paper, chosen on 2000-2004 simulations with ETF factors): buy to open when s < −1.25; sell to open when
   s > +1.25; close a long when s > −0.50; close a short when s < +0.75. Long the stock and short the factor
   portfolio, or the reverse.
4. Every parameter uses data up to the decision bar. A hedge ratio or a factor set fitted on the whole sample is
   lookahead.

## Parameters
Window (60 days), number of factors or choice of ETFs, entry and exit s-scores, minimum liquidity, maximum half-life,
costs and borrow, how the book is sized (equal risk per name, or a weight on 1 / sigma_eq).

## Variants and where schools disagree
- **Distance method** (Gatev, Goetzmann and Rouwenhorst, 2006): match stocks by the smallest gap between normalised
  prices, then trade the gap. Daily data 1962 to 2002 gave up to 11% a year of excess return and the profits typically
  exceeded conservative cost estimates (abstract). Do and Faff (2010) confirm that profit keeps falling but found the
  strategy strong in long turbulent periods, including the 2007-09 crisis (abstract).
- **Cointegration** pairs and baskets: Engle-Granger and Johansen ([[Cointegration and Pairs]]).
- **PCA against ETF factors:** Avellaneda and Lee found PCA factors gave an average annual Sharpe ratio of 1.44 over
  1997-2007, but only 0.9 over 2003-2007, and ETF factors 1.1 over 1997-2007 with a similar fall after 2002 (the working
  paper's abstract; the published version may differ).
- **Kalman filter** hedge ratios that update every bar ([[Kalman Filter for Trading]]).
- **Machine-learned signals** on the same residuals: more flexible, more room to overfit
  ([[Deflated Sharpe Ratio and Backtest Overfitting]]).

## Pitfalls
- **Crowding and the August 2007 unwind.** Khandani and Lo (2007) argue that the losses of quantitative equity
  market-neutral funds in early August 2007 started with the rapid unwind of one or more large portfolios, which then
  forced other portfolios to sell. A strategy that works because many follow it can fail when they leave together.
- **Decay.** Both the pairs and the residual literature report profit falling after the early 2000s.
- **A model that breaks.** A merger, rights issue or a change in the business ends a relation. Re-test on a rolling
  window and stop when the fit fails.
- **Data snooping.** 500 stocks give about 125,000 pairs. Thousands pass a 5% test by chance
  ([[Cointegration and Pairs]], Pitfalls).
- **Two-leg costs.** Two fees, two spreads, borrow and, on perpetual futures, funding on the short leg.
- **Stale prices** make a spread revert because of the stale quote, not the market.
- **The long-only trap.** Dropping the short leg leaves a long stock position with the stock's own drift, not a
  hedged trade.

## Data required
Adjusted prices on a shared calendar for every stock and factor, a liquidity filter, sector or ETF returns, borrow
cost and (for perpetual futures) funding history.

## In Lemma
- **IDX: fails and has no short leg.** In [[2026-11-27 Time-series tests on IDX]], only 4 of 18 linked pairs were
  cointegrated on 2018-2023, and all 4 broke in 2024-2026. The long-short version lost in sample. A retail IDX account
  cannot short, so Rassam's IDX trading is long-only. The long-only version is not a pairs edge: it is a long stock
  position that carries the stock's drift.
- **Crypto, one leg: failed in round 7.** [[2026-12-04 Crypto strategies round 7, new sources]], relative search:
  finalist F2 (a coin lagging BTC, rebound long) scored +0.586R on validation and **-0.385R** on the one holdout look
  (721 trades, 22.6% wins, grade F; the validation edge was the 2023 alt rebound). Finalist F1 (coin against ETH) got
  no holdout look after the edge critic rejected it. Both were traded on one leg and carried market direction.
- **Crypto, two legs: failed in round 9** ([[2026-12-05 Quant concepts round 9]], section 2). Market-neutral perps with real funding on both legs,
  entries 2020 to 2024-06: Engle-Granger pairs 265 trades, 48.3% wins, −0.47% a trade after costs; Avellaneda-Lee
  residual reversal on a BTC + ETH model 1,855 trades, 57.1% wins, −1.20% a trade, below every one of 200 random books.
  Residuals kept trending; the mirror (residual momentum) is untested.
- **Shown:** Quant → Arbitrage, pair spread against its 2018-2023 band and the rolling two-year Engle-Granger p.
- The DSL has a BTC input (`btc("close")`) but, as of 2026-11-27, no general spread function and no pairs strategy file
  ([[Cointegration and Pairs]], In Edgewise).

## Sources (checked 2026-12-05)
- Avellaneda, M. and Lee, J.-H. (2010). Statistical arbitrage in the US equities market. *Quantitative Finance*
  10(7), 761-782. https://econpapers.repec.org/RePEc:taf:quantf:v:10:y:2010:i:7:p:761-782. The s-score, the 60-day
  window, the 1.25 / 0.75 / 0.50 thresholds and the Sharpe figures were read in the author's working-paper PDF
  (version dated 2009-06-16): https://www.math.nyu.edu/faculty/avellane/AvellanedaLeeStatArb20090616.pdf
- Gatev, E., Goetzmann, W. N. and Rouwenhorst, K. G. (2006). Pairs Trading: Performance of a Relative-Value
  Arbitrage Rule. *Review of Financial Studies* 19(3), 797-827.
  https://econpapers.repec.org/RePEc:oup:rfinst:v:19:y:2006:i:3:p:797-827 (abstract read)
- Do, B. and Faff, R. (2010). Does Simple Pairs Trading Still Work? *Financial Analysts Journal* 66(4), 83-95.
  https://ideas.repec.org/a/taf/ufajxx/v66y2010i4p83-95.html (abstract read)
- Khandani, A. E. and Lo, A. W. (2007). What Happened to the Quants in August 2007? *Journal of Investment
  Management* 5, 29-78. https://web.mit.edu/Alo/www/Papers/august07.html (summary page read)

## Links
[[Cointegration and Pairs]] · [[Stationarity and Unit Roots]] · [[Kalman Filter for Trading]] ·
[[Stochastic Models]] · [[Factor Models]] · [[Short-Term Reversal]] · [[Merger Arbitrage]] ·
[[Convertible Arbitrage]] · [[Capital Structure Arbitrage]] · [[Volatility Arbitrage]] ·
[[Time-Series Tests for Trading]] · [[Quant]]
