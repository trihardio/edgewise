---
type: concept
status: draft
family: Quant
aliases: ['Confluence', 'Signal stacking', 'Filter stacking', 'Industry momentum filter', 'Sector filter', 'Signal correlation', 'Effective number of bets']
detector: none yet (sector rank filter and signal-overlap statistics are backtest options, see the rule section)
tags: [concept, quant, confluence, momentum, overfitting, idx]
source: claude
updated: 2026-12-05
---
# Combining Signals and Confluence

## Definition
**Confluence** means a trade is taken only when several signals agree (AND logic) or a score adds them up. A new signal adds information only
if it is not a function of what the others already measure. Two cases:
- **New information:** a different data source or horizon (value and momentum; price and sector; a 5-day and a 200-day trend).
- **Same bet counted twice:** several rules that are functions of the same trailing prices (52-week high, an EMA stack, ADX, RSI above 50).

## What the evidence says
### Sector and industry momentum
- **Moskowitz and Grinblatt (1999)**, "Do industries explain momentum?", *Journal of Finance* 54(4), 1249-1290. Stock momentum is
  significantly less profitable once industry momentum is controlled for. Industry momentum strategies stay highly profitable after
  controls for size, book-to-market, stock momentum, cross-sectional dispersion and microstructure. They identify industry momentum as the
  source of much of stock momentum profit at 6 to 12 month horizons. (Abstract wording from RePEc; the profit table was not read.)
- **Grundy and Martin (2001)**, *Review of Financial Studies* 14(1), 29-78. Industry effects are not the main driver of momentum; ranking on
  the stock-specific part of returns gives higher profits than ranking on total returns. So the industry result is contested.
- The tests are monthly **portfolio sorts**. I found no test of a sector rank used as an entry filter on single-stock daily trend trades,
  and nothing on IDX.

### When combining adds information
- **Asness, Moskowitz and Pedersen (2013)**, "Value and momentum everywhere", *Journal of Finance* 68(3), 929-985. Value and momentum premia
  appear in eight markets and asset classes. The two are negatively correlated, within and across asset classes, and an equal-weighted
  combination does better in risk and return than either one. (Abstract wording via summaries; Sharpe figures not read.)
- **Han, Zhou and Zhu (2016)**, "A trend factor: any economic gains from using information over investment horizons?", *Journal of Financial
  Economics* 122(2), 352-375. One factor built from moving-average prices of several lengths. Its Sharpe ratio is more than double those of the
  short-term reversal, momentum and long-term reversal factors taken one at a time. Same price series, several horizons.
- Arithmetic of diversifying signals (standard result behind [[Fundamental Law of Active Management]]): for N signals with the same Sharpe and
  average pairwise correlation rho, the combined Sharpe is `SR * sqrt(N / (1 + (N - 1) * rho))`. The effective number of independent bets is
  `N / (1 + (N - 1) * rho)`. Five signals with rho 0.8 give 1.19 bets. Five with rho 0.2 give 2.78.

### When it is the same bet twice
- No peer-reviewed test found of whether stacking RSI, stochastic and MACD adds predictive power. Practitioner pages say they are
  overlapping momentum tools. One Substack reports correlations of 0.88 (RSI and stochastic) and 0.84 (RSI and MACD) without a dataset
  (unverified). A broker blog claims a joint RSI and MACD signal beat either alone (+2.8% against +0.4% in five days) with no study cited (unverified).
- Stacking AND filters shrinks the sample: four filters that each keep half of the signals independently keep 6% of them. The gate
  `config/risk.yaml -> backtest_gates` wants at least 100 trades.

### The multiple-testing cost
- **Harvey, Liu and Zhu (2016)**, "... and the cross-section of expected returns", *Review of Financial Studies* 29(1), 5-68. A new factor should clear a
  t-ratio above 3.0 given how many have been tried, and most claimed findings in financial economics are likely false.
- **Bailey, Borwein, López de Prado and Zhu (2014)**, "Pseudo-mathematics and financial charlatanism", *Notices of the AMS* 61(5), 458-471. High
  simulated performance is easy to reach after a small number of configurations are tried; the more tried, the higher the odds the backtest is
  overfit; few authors report the count. Detail on the deflated Sharpe ratio is in [[Deflated Sharpe Ratio and Backtest Overfitting]].
- Counting: K optional on/off filters give `2^K` combinations before thresholds. Ten filters give 1,024 trials. Selecting the best of N trials with
  no true edge produces an expected best Sharpe that grows roughly with `sqrt(2 ln N)` times the spread of trial Sharpe ratios (standard
  extreme-value result; the exact deflated formula is in the note linked above).

## Objective rule a backtest could code
No lookahead: every signal is evaluated on bars closed at the decision time.
1. **Sector rank filter.** Sector return over L sessions (L = 120 or 250, skip the latest 20), computed from an equal-weighted index of the
   sector's members as listed at that date. Allow an entry only if the stock's sector ranks in the top third (or top half). Compare to the
   same entries without the filter, same exits, same costs.
2. **Stock against sector.** Add the stock's own L-session return minus its sector's. Test the sector rank and the relative strength apart and together
   (the Grundy and Martin result says the stock-specific part may matter more).
3. **Overlap statistics before adding a confluence.** For each pair of signals, the phi correlation of daily fire flags on the design sample; for
   each pair of strategies, the share of trades that open on the same symbol within 3 sessions, and the correlation of daily strategy P&L. Treat a
   pair with phi above a set limit (to be tuned on design data, not assumed) as one signal.
4. **Marginal value.** Add one confluence at a time. Keep it if profit factor and compound return rise on the held-out years **and** the trade
   count stays above the gate. Record N, the number of filter combinations and thresholds tried.

## Parameters
| Name | Default | Notes |
|---|---|---|
| L (sector lookback) | 120 to 250 sessions | monthly horizon in the papers is 6 to 12 months |
| skip | 20 sessions | avoids short-term reversal |
| rank cut | top third | top half as the loose version |
| sector list | see Pitfalls | needs a point-in-time membership list |
| phi limit | tune on design data | no published value |

## Pitfalls
- A sector filter needs sector membership **as it was on each date**. The vault records that IDX-IC sector lists had no reachable source and the
  heatmap groups by Yahoo Finance sectors ([[IDX]], data notes). A current list applied to old dates is lookahead.
- Few IDX sectors are large; with a handful of members a sector index is one stock.
- A filter that raises win rate by removing trades is not an improvement unless compound return and profit factor also rise.
- Backtest history is short (2018 onwards on the design data), which limits how many combinations can be judged ([[Time-Series Tests for Trading]]).
- Different strategies on the same stocks and dates are one position in portfolio terms.

## What this means for Edgewise
Published support for sector momentum is for monthly portfolios, is contested, and has no IDX test, so a sector filter is a hypothesis worth one
clean test, not a known gain. Confluences built from the same trailing prices are likely the same bet counted twice: the seven IDX trend strategies
should be checked for trade overlap before anyone reads agreement between them as confirmation. Adding a signal from another source (breadth,
foreign flow, sector) has a better case than adding another price indicator. Every added filter raises the trial count, so log it.
Related: [[Cross-Sectional Momentum]], [[Market Breadth]], [[Sector Contribution]], [[52-Week High Anchoring]].

## Sources
- Moskowitz and Grinblatt 1999: https://ideas.repec.org/a/bla/jfinan/v54y1999i4p1249-1290.html ; https://econpapers.repec.org/RePEc:bla:jfinan:v:54:y:1999:i:4:p:1249-1290 (abstract via search summary)
- Grundy and Martin 2001: https://econpapers.repec.org/RePEc:oup:rfinst:v:14:y:2001:i:1:p:29-78 ; https://researchportalplus.anu.edu.au/en/publications/understanding-the-nature-of-the-risks-and-the-source-of-the-rewar/ (abstract via search summary)
- Asness, Moskowitz and Pedersen 2013: https://econpapers.repec.org/RePEc:bla:jfinan:v:68:y:2013:i:3:p:929-985 ; https://www.chicagobooth.edu/review/better-bet (summaries)
- Han, Zhou and Zhu 2016: https://ideas.repec.org/a/eee/jfinec/v122y2016i2p352-375.html (abstract via search summary)
- Harvey, Liu and Zhu 2016: https://nber.org/papers/w20592 ; https://econpapers.repec.org/RePEc:oup:rfinst:v:29:y:2016:i:1:p:5-68. (abstract via search summary)
- Bailey, Borwein, López de Prado and Zhu 2014: https://scholarworks.wmich.edu/math_pubs/40/ (abstract via search summary)
- Indicator-overlap claims (unverified): https://halleytech.substack.com/p/the-indicator-trap ; https://www.swissquote.com/en-ch/private/inspire/blog/technical-analysis/are-more-indicators-better-trading-decisions
