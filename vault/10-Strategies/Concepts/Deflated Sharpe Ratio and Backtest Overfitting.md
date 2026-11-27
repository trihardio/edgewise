---
type: concept
status: draft
family: Quant
aliases: ['Deflated Sharpe ratio', 'DSR', 'Probability of backtest overfitting', 'PBO', 'CSCV', 'Multiple testing', 'Data snooping', 'Backtest overfitting']
detector: not built (reference; Edgewise's guards are backtest_gates, walk-forward, Monte Carlo and rationed out-of-sample looks)
tags: [concept, quant, validation, overfitting, statistics]
source: claude
updated: 2026-11-27
---
# Deflated Sharpe Ratio and Backtest Overfitting

## Definition
Try enough ideas and the best one will look good by luck. Three tools measure that:

**Deflated Sharpe ratio** (Bailey and López de Prado 2014). The probability that the true Sharpe ratio is above zero, after
correcting for the number of trials, short samples and non-normal returns:

$$\text{DSR} = \Phi\!\left(\frac{(\widehat{SR}-SR_0)\sqrt{T-1}}{\sqrt{1-\hat\gamma_3\,\widehat{SR}+\frac{\hat\gamma_4-1}{4}\,\widehat{SR}^{2}}}\right)$$

$\widehat{SR}$ is the best Sharpe found, T the number of returns, $\hat\gamma_3$ skew, $\hat\gamma_4$ kurtosis. $SR_0$ is the Sharpe the best
of N unskilled trials would reach by luck; it grows with N and with the spread of trial Sharpe ratios (formula from the paper, as I recall it;
the exact form of $SR_0$ with the Euler-Mascheroni constant was not re-checked in this session). Plain reading: a Sharpe of 1.0
is impressive from one trial and ordinary from 1,000.

**Probability of backtest overfitting (PBO)**, Bailey, Borwein, López de Prado and Zhu. Split the history into blocks, form every
combination of half the blocks as "in-sample" and the rest as "out-of-sample" (combinatorially symmetric cross-validation, CSCV). In each
split, pick the best in-sample strategy. PBO is the share of splits where that pick ranks **below the median** out of sample.
PBO near 0.5 or more means the selection step adds nothing.

**Multiple-testing hurdle**, Harvey, Liu and Zhu (2016): a new factor should clear a t-ratio of about **3.0**, not 2.0.

## Why it should work
It is statistics, not a market effect. Each extra variant tried is another draw from a noisy distribution. The best draw is biased upward.
The correction needs the **count** of draws, which is the number people forget to record.

## Evidence in the literature
- Bailey and López de Prado (2014), *Journal of Portfolio Management* 40(5), 94-107 (DOI 10.3905/jpm.2014.40.5.094): the DSR corrects for selection
  bias from multiple testing and for non-normal returns; it also accounts for sample length.
- Bailey, Borwein, López de Prado and Zhu, "The Probability of Backtest Overfitting", *Journal of Computational Finance* 20(4) (2017; SSRN
  2015 forthcoming; DOI 10.21314/JCF.2016.322). CSCV gives reasonable PBO estimates with small errors in their tests. They argue
  hold-out is unreliable for investment backtests.
- Harvey, Liu and Zhu (2016), *Review of Financial Studies* 29(1), 5-68: a multiple-testing framework, a time series of cutoffs back to
  1967, and the conclusion that most claimed findings in financial economics are probably false. I did not confirm the "316 factors"
  count in this session.
- **Publication decay.** McLean and Pontiff (2016, *Journal of Finance* 71(1), 5-32): about 32% lower bound on the publication effect over 97
  predictors (excerpt only). Selection bias and crowding both push the same way.

## Emerging markets / Indonesia evidence
None found specific to IDX. The maths do not depend on the market. IDX makes it worse: a short post-2018 sample, a few regimes, and a heavy
tail from few big winners mean fewer independent observations than the trade count suggests.

## How it backs a confluence in Edgewise
It backs **process**, not a signal. How Edgewise's rules map:
- **Rationed out-of-sample looks.** The Decision Log records a round where research agents designed on in-sample trades with
  out-of-sample looks rationed (two per strategy, one for the hourly family) and logged. That is the right instinct: every
  look at the held-out data is a trial. The same log's honesty note counts about 30 hourly conditions screened to find three, and 21
  out-of-sample looks across 15 strategies in that round. Those are the N that a DSR would need.
- **Gates.** `config/risk.yaml -> backtest_gates` (min trades 100, profit factor 1.3, expectancy 0.15R, out-of-sample at least 50% of
  in-sample) are single-strategy tests. They do not know how many variants were tried. A strategy that passes after 20 variants is weaker evidence
  than one that passes first time.
- The 52-Week v6 note already says: "Third OOS look on All IDX in this round: a candidate, not a result"
  ([[IDX 52-Week High Hold]]).
- Hypothesis for a validator step: record N (variants and looks) in each strategy note; compute the DSR from the trade-return series
  with N, skew, kurtosis; run CSCV when there are several parameter sets. Report both next to the gate result.
- Rules of thumb that need no code: freeze the rule before the held-out look; count every look; prefer a plateau of parameters over a
  peak; a t-stat below 3 on a screened idea is a hint, not a finding.

## In Edgewise
- Function: not built. Related: walk-forward and Monte Carlo (`src/edgewise/backtest/montecarlo.py`), `backtest_gates`.
- Who reads it: backtest validator (main user), strategy-lab edge-critic (count of variants tried), strategy-lab designer (ration looks),
  trade-planner not needed.
- Measured on IDX: see [[2026-11-27 Quant anomalies on IDX]]

## Sources
- Bailey and López de Prado 2014: https://papers.ssrn.com/abstract=2460551 ; https://en.wikipedia.org/wiki/Deflated_Sharpe_ratio (background) (checked 2026-11-27)
- Bailey, Borwein, López de Prado, Zhu: https://papers.ssrn.com/abstract=2326253 ; https://ideas.repec.org/a/rsk/journ0/2471206.html (checked 2026-11-27)
- Harvey, Liu, Zhu 2016: https://www.nber.org/papers/w20592 ; https://econpapers.repec.org/RePEc:oup:rfinst:v:29:y:2016:i:1:p:5-68. (checked 2026-11-27)
- McLean and Pontiff 2016: https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 (checked 2026-11-27)
- Vault: `vault/90-Decisions/Decision Log.md` (rationed looks and honesty note; read 2026-11-27); [[Probability and Statistics for Trading]]
