---
type: concept
status: draft
family: Quant
aliases: ['Markov switching', 'Hamilton filter', 'HMM', 'Hidden Markov model', 'Bull and bear regimes', 'Regime filter']
detector: not built (the measured regime filter is `breadth(n)`, edgewise.data.breadth:for_bars)
tags: [concept, quant, regime, time-series, idx]
source: claude
updated: 2026-11-27
---
# Regime Switching Models

## Definition
Markets behave differently in different states: calm and rising, or wild and falling. A regime-switching model says the data come from
one of a few hidden states, and the state changes by chance. Hamilton (1989) put the mean growth of a series in a state $s_t$ that follows a
Markov chain:

$$y_t = \mu_{s_t} + \varepsilon_t,\quad \varepsilon_t \sim N(0,\sigma^2_{s_t}),\qquad P(s_t=j \mid s_{t-1}=i) = p_{ij}$$

The state is **not observed**. The model gives, each day, a probability of being in each state (the "filtered probability"), from the
data up to that day. A **hidden Markov model (HMM)** is the same idea in other words: hidden states, a transition matrix, and a
return distribution per state. Fit by maximum likelihood (EM algorithm).

## Why it should work
- **Risk, not mispricing.** Volatility and correlation do come in clusters ([[Volatility Targeting and Managed Portfolios]]), so
  one set of parameters for all days fits badly. Separate states fit better.
- **Practical use.** Do not predict the next return. Use the state to **switch the strategy on or off** or to change the size.

## Evidence in the literature
- Hamilton (1989), *Econometrica* 57(2), 357-384. Models US GNP growth with a discrete Markov state and infers the shifts by maximum
  likelihood. A typical recession corresponds to a permanent drop of about 3% in the level of GNP (abstract). A re-examination found
  some cross-regime restrictions rejected and a three-regime model more robust (Boldin, as summarised).
- Hamilton and Susmel (1994) extend it to ARCH volatility (named in a search summary; not read).
- **The trade-off.** In-sample fit is easy; real-time use is hard. The filtered probability lags: the model tells you the regime changed
  a few days after it changed. States can flip on noise, and the number of states is a choice (two or three). A model that looks
  good on the full sample has used future data to fit its parameters. Backtest it with parameters re-fit only on past data
  (walk-forward).
- **Decay.** Not a return predictor, so McLean and Pontiff (2016) does not apply directly.

## Emerging markets / Indonesia evidence
Several small Indonesian studies apply it to IHSG; all read at abstract level.
- Prasasti, Sugiyanto and Subanti (2023): monthly IHSG, Jan 1990 to Oct 2022, two-state MS-ARCH(2,1) for currency-crisis risk;
  reported no crisis signal for Nov 2022 to Oct 2023.
- Ananda (2015, cited in that paper): three-state volatility plus Markov switching to detect financial crises from IHSG.
- A Neliti paper on IHSG bull and bear segmentation: bullish periods about 61% of observations across 1997-2013 (summary).
- 2008 UGM thesis (SWARCH on IHSG daily 1990-2008, no full text) and a 2020 paper on LQ45 (Markov-switching EGARCH, 1997-2017).
None gives a trading result net of costs.

## How it backs a confluence in Edgewise
Edgewise already has a **measured** regime filter, which is simpler and needs no hidden state: [[Market Breadth]].
`breadth(50) > 0.5` splits IDX into a regime where 20-session returns after known setups were positive and one where they were negative,
in-sample and out-of-sample (the Market Breadth note's table). That is the same job a two-state HMM would do, using observed
data and no fitting.
- Hypothesis: a two-state model on **breadth itself**, or on IHSG returns, would add a probability instead of a hard 40%/50% cut, and could
  catch the middle band (40-50%, "mixed"). It must beat the threshold out of sample to be worth the extra moving parts.
- Other observed regime inputs in the DSL: `adx(14)`, `efficiency(close,n)`, `vratio(x,q,n)`, `pct_rank(atr(14)/close,250)` (see
  [[Variance Ratio and Hurst]], [[Time-Series Tests for Trading]]).

## In Edgewise
- Function: no HMM or Markov-switching code. `breadth(n)` is the measured filter ([[Market Breadth]]).
- Who reads it: research technicals (name the regime before reading a setup), strategy-lab designer and edge-critic (every
  strategy needs a regime story; a model fit on the full sample is a leak), backtest validator (split results by regime; regime
  fit only on past data), trade-planner (skip a trade in an off regime), screener.

## Sources
- Hamilton 1989: https://econpapers.repec.org/RePEc:ecm:emetrp:v:57:y:1989:i:2:p:357-84 ; https://www.econometricsociety.org/publications/econometrica/1989/03/01/new-approach-economic-analysis-nonstationary-time-series-and ; overview https://econweb.ucsd.edu/~jhamilton/palgrav1.pdf (checked 2026-11-27)
- Indonesia: https://jist.publikasiindonesia.id/index.php/jist/article/download/608/1094 ; https://media.neliti.com/media/publications/260885-none-e783370f.pdf ; https://etd.repository.ugm.ac.id/penelitian/detail/134773 ; https://jai.ipb.ac.id/index.php/jmo/article/view/22471/14917 (checked 2026-11-27)
- Vault: [[Market Breadth]] (read 2026-11-27)
