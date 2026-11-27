---
type: concept
status: draft
family: Quant
aliases: ['Betting against beta', 'BAB', 'Low-volatility anomaly', 'Idiosyncratic volatility puzzle', 'Flat security market line']
detector: edgewise.quant.capm.rolling_capm (beta, resid_vol columns); sorts in scripts/learn_capm.py
tags: [concept, quant, asset-pricing, anomaly]
source: claude
updated: 2026-11-25
---
# Low-Beta Anomaly

## Definition
The CAPM ([[CAPM and Beta]]) says expected return rises in a straight line with beta. Many studies find the line is
**flatter** than that: high-beta stocks earn less than the model says, low-beta stocks more. The **low-beta anomaly** is that
low-beta (and low-volatility) stocks have had equal or better returns than high-beta ones, so risk-adjusted returns are better
at the bottom. **Betting against beta (BAB)** is the trade built on it: long low-beta stocks, short high-beta stocks, each side
scaled to beta 1 (so the low-beta side is leveraged) so that the net market exposure is zero.

Two related facts are often mixed up with it:
- **Low volatility** (total volatility) is not the same as low beta, but the two overlap.
- **Idiosyncratic volatility** (what is left after beta): the published finding is that stocks with high residual volatility
  earned low returns.

## Objective detection rule
At each month end, using only returns up to that close:
1. Beta over 252 daily returns against the benchmark (`rolling_capm`, column `beta`). Residual volatility is column `resid_vol`.
2. Rank the universe on beta. Quintile 1 = lowest. Same for residual volatility.
3. Test: next-month return from the next open (not the signal bar's close) for each quintile; compare Sharpe and the share of
   positive months.
4. BAB weights, per Frazzini and Pedersen: low-beta side weight `1 / beta_L`, high-beta side `1 / beta_H`, both long and short
   funded at rf. **Not built here:** it needs leverage and shorting; IDX is effectively long-only for retail
   (`config/markets.yaml`, short_selling false) and live execution is off.

## Parameters
| Name | Default | Notes |
|---|---|---|
| beta window | 252 days | Frazzini and Pedersen use a longer correlation window than volatility window and shrink beta toward 1 (details unverified here). |
| groups | quintiles | 7 to 9 names a quintile on LQ45, 17 to 19 on the Nasdaq-100 list. |
| holding | 1 month | Rebalance monthly. |

## Variants and where schools disagree
- **Why does it exist?** Frazzini and Pedersen: investors who cannot or will not use leverage bid up high-beta stocks.
  Baker, Bradley and Wurgler: managers judged against a fixed benchmark avoid low-beta stocks (they would trail it in rallies),
  and investors like lottery-like high-volatility stocks. Both are demand stories, not risk stories.
- **Is it real?** Novy-Marx and Velikov argue the measured BAB performance depends on Frazzini and Pedersen's own beta
  estimation method (named in a search result, paper not read, venue unverified).
- **Low beta vs low volatility:** low-volatility funds mostly hold utilities, staples and banks; the industry bet is part of
  the return. Asness, Frazzini and Pedersen (2014, *Financial Analysts Journal*) say BAB also works inside industries.

## Pitfalls
- **Beta noise:** quintiles sorted on a noisy beta mix up the middle; spreads shrink.
- **A low-beta tilt tends to hold up when the market falls and lag in rallies** (that is what low beta means), so one sample's
  result is mostly a statement about the market path. The Nasdaq-100 out-of-sample window below is a long rally: high beta won.
- **Not a free lunch:** the long-short version needs leverage and shorting costs; a long-only low-beta tilt is a lower-risk
  portfolio, not necessarily a higher-return one.
- **Concentration:** low-beta names cluster in a few sectors; test industry-neutral.
- **Survivorship** (today's index lists) inflates average returns in every group.

## Data required
Daily closes for the universe and a benchmark; shorting and financing data for the full BAB version (not free here).

## Used by
- Not used by a strategy or the screener. The measurement below says it should not be.
- [[Factor Models]], [[Cross-Sectional Momentum]], [[Volatility Estimators]] (residual volatility is a different measure from Yang-Zhang volatility).

## Evidence
- **Black, Jensen and Scholes (1972)**, *Studies in the Theory of Capital Markets* (Praeger): early test of the CAPM; see the note in
  [[CAPM and Beta]] (the exact direction of the slope result is unverified).
- **Fama and French (1992)**, *Journal of Finance* 47(2), 427-465: beta has a flat relation to average returns, 1963-1990. Abstract checked.
- **Frazzini and Pedersen (2014)**, "Betting against beta", *Journal of Financial Economics* 111(1), 1-25: with leverage and margin
  constraints, a BAB factor (long leveraged low-beta, short high-beta) earns significant risk-adjusted returns in each asset
  class studied, and high beta is associated with low alpha in US equities and 20 international equity markets. Abstract checked.
- **Baker, Bradley and Wurgler (2011)**, "Benchmarks as Limits to Arbitrage: Understanding the Low-Volatility Anomaly",
  *Financial Analysts Journal* 67(1), 40-54: high-beta and high-volatility stocks underperformed low-beta and low-volatility
  stocks over 1968-2008; benchmarking is the proposed reason. Abstract checked.
- **Ang, Hodrick, Xing and Zhang (2006)**, "The Cross-Section of Volatility and Expected Returns", *Journal of Finance* 61(1), 259-299:
  stocks with high idiosyncratic volatility had very low average returns, not explained by aggregate volatility risk, size, value,
  momentum or liquidity. Checked on the NBER working-paper abstract; the published wording may differ.

## Measured on Edgewise data (2026-11-25)
Setup, bar sanity and survivorship warning are in [[CAPM and Beta]] (same script, `scripts/learn_capm.py`, JSON
`vault/10-Strategies/assets/concepts/learn-capm.json`). IS ends 2023-03-31; OOS is 42 months.

**H2, low beta against high beta.** In both universes and both periods the 95% interval of the Sharpe difference (lowest minus
highest beta quintile) covers zero, and the sign flips between IS and OOS (IDX +0.37 IS, -0.08 OOS; Nasdaq-100 +0.43 IS,
-0.63 OOS). Q1 mean next-month returns (%): IDX IS 1.63 vs Q5 1.36; OOS -0.01 vs 0.28; Nasdaq-100 IS 1.81 vs 2.31; OOS 0.98 vs 5.56.
Positive-month rate of the low-beta quintile (portfolio level): IDX IS 52.6% vs universe 61.9%; Nasdaq-100 IS 70.7% vs 69.7%.
**Verdict: no edge. Neither confirms nor refutes the published anomaly; 42 OOS months cannot detect a spread under about 3% a month.**

**H5, residual volatility quintiles** (top minus bottom, %/month, published sign is negative):

| Universe | IS (95% CI) | OOS (95% CI) | Verdict |
|---|---|---|---|
| IDX LQ45 | +0.96 (-0.97, +3.01) | +2.02 (-1.60, +5.68) | inconclusive (sign opposite) |
| Nasdaq-100 | +1.10 (-0.17, +2.40) | +4.68 (+0.96, +8.32) | contradicts, OOS only |

High residual-volatility stocks had the **higher mean but a lower hit rate** of positive months in the IS period (IDX 44.9% of
stock-months positive vs 51.0% for the universe, difference -10.0 to -2.2 points; Nasdaq-100 54.8% vs 57.8%, -5.8 to -0.2): the
payoff is skewed (a few big winners). It is a lottery pattern, which is consistent with the demand story, but in 2023-2026 the
winners paid. One regime; do not trade it.

**H6, crypto: is beta to BTC just leverage?** 20 large Binance USDT alts (ETH BNB XRP ADA SOL DOGE LTC LINK DOT TRX AVAX ATOM UNI XLM
ETC BCH FIL NEAR AAVE ALGO, picked by hand today: survivors). 180-day beta against BTC on daily bars (data from 2020-01), decision each
Sunday close, entry Monday open, 7-day return. 333 weeks (233 IS to 2024-12-15, 100 OOS), 6400 alt-weeks. Weeks are split by BTC's own
**following** week sign. That uses the future, so it describes what beta is; it is not a trading rule.

| Weeks | BTC mean | Slope of alt return on beta (%/wk per 1.0 beta) | Slope minus BTC return (95% CI) |
|---|---|---|---|
| BTC up, IS (126) | +7.01 | +1.32 (-1.92, +4.59) | -5.69 (-9.15, -2.44) |
| BTC up, OOS (46) | +4.33 | +2.30 (+0.51, +4.28) | -2.03 (-3.25, -0.74) |
| BTC down, IS (107) | -5.28 | -4.22 (-8.29, +1.39) | +1.06 (-3.20, +6.46) |
| BTC down, OOS (54) | -4.21 | -3.72 (-5.31, -2.06) | +0.49 (-0.87, +1.91) |

If beta were pure leverage the slope would equal BTC's return in both kinds of week. In **down weeks it does** (the gap covers zero):
a high-beta alt falls about beta times as much as BTC. In **up weeks it does not**: the slope is only about a fifth (IS) to a half (OOS) of
BTC's return, and the gap is negative with the interval excluding zero in both IS and OOS. High-beta alts captured less than
beta x BTC on the way up. Top minus bottom beta quintile, all weeks: -0.61 (-2.15, +1.24) IS, -0.85 (-2.03, +0.43) OOS: no unconditional
beta payoff (inconclusive). **Verdict:** beta to BTC works as downside leverage, not upside leverage. That is a statement for
sizing (do not expect beta x BTC in a rally), not for picking.

## Connections (2026-11-27)
- **Same object, other name:** H5 (residual volatility quintiles) is the [[Idiosyncratic Volatility Puzzle]]. The lottery pattern it found (higher mean, lower hit rate, skewed payoff) is the [[MAX Effect (Lottery Stocks)]] story. Both notes may say more than this one; read them.
- **Skewed payoff:** a few big winners and many small losers is a fat right tail. See [[Fat Tails and Jarque-Bera]].
- **Leverage and sizing:** BAB scales each side to beta 1, which is a form of [[Volatility Targeting and Managed Portfolios]].
- **Power:** 42 out-of-sample months cannot detect a spread under about 3% a month. See [[Deflated Sharpe Ratio and Backtest Overfitting]].
- **Use:** could back a calmer long book (US) or veto a high-residual-volatility pick. Measured here: no edge on LQ45 or Nasdaq-100, and the residual-volatility sign was opposite to the published one once at 95%. IDX is re-tested in [[2026-11-27 Quant anomalies on IDX]] (check it). Crypto: beta to BTC works as downside leverage only. Do not port.
