---
type: concept
status: draft
family: Quant
aliases: ['Triple-barrier method', 'Meta-labeling', 'Meta labels', 'Barrier labels', 'López de Prado labeling']
detector: src/edgewise/quant/metalabel.py (labels, purged walk-forward, L2 logistic, model file; 2026-12-10). The barriers are the strategy exits (stop, target, time_stop_bars)
tags: [concept, quant, labeling, machine-learning, exits]
source: claude
updated: 2026-12-10
---
# Triple Barrier and Meta-Labeling

## Definition
Two ideas from López de Prado, *Advances in Financial Machine Learning* (Wiley, 2018), chapter 3.

**Triple-barrier labeling.** Do not label a trade by "price after N days". Label it by what happens first on the way:
1. **Upper barrier**: profit-take. Label +1.
2. **Lower barrier**: stop-loss. Label -1.
3. **Vertical barrier**: time limit expires first. Label 0 (or the sign of the return at expiry).
The horizontal barriers are usually set as multiples of estimated volatility, so a quiet stock gets tight barriers and a wild one wide
barriers:

$$\text{upper} = P_0\,(1 + k_{pt}\,\hat\sigma),\qquad \text{lower} = P_0\,(1 - k_{sl}\,\hat\sigma),\qquad \text{vertical} = t_0 + h$$

**Meta-labeling.** A first model (the **primary** signal) decides the **side** (long or short). A second model learns, from features known at
entry, **whether to act on that signal and how big to bet**. Its label is 1 if the primary trade hit the profit barrier, else 0. The second model
raises precision (fewer false positives) at some cost to recall, and it keeps the primary rule readable.

## Why it should work
- **Labels match the way we trade.** A fixed-horizon label ignores that a real trade is stopped out early. Triple barrier labels the path.
- **Separating side from size.** Deciding direction and deciding conviction are different problems. A simple rule for direction plus a
  second filter for "take it or skip it" is easier to test than one big model.
- **Risk, not behaviour.** Nothing here is a market effect; it is a better way to build a training or test set.

## Evidence in the literature
- López de Prado (2018), *Advances in Financial Machine Learning*, Wiley. Chapter 3 sections: 3.2 fixed-time horizon method, 3.4
  triple-barrier method, 3.5 learning side and size, 3.6 meta-labeling, 3.7 how to use meta-labeling (table of contents). Definitions above are
  checked against third-party descriptions (a blog, library docs, a research paper); I did not have the book text.
- Hudson & Thames and others report that meta-labeling can improve signal efficacy; that is a vendor/blog claim, and I have no peer-reviewed
  effect size to quote. Treat the claim as untested for Edgewise.
- **Decay and overfitting.** The more features you give the second model, the easier it is to overfit; see
  [[Deflated Sharpe Ratio and Backtest Overfitting]].
- McLean and Pontiff (2016): not applicable, this is not a return predictor.

## Emerging markets / Indonesia evidence
None found. Labeling is a method.

## How it backs a confluence in Edgewise
Edgewise already uses the **barriers**: a trade has a stop (`stop: {type: atr, mult: 3}`), a target (`{type: rr, value: 2}` or none) and a time
limit (`time_stop_bars`, `soft_time_stop_bars`). If both stop and target are touched in one bar the stop is assumed, which is the
conservative way to resolve a bar (`docs/strategy-dsl.md`). So a backtest trade file already carries a triple-barrier outcome: stopped, target, or timed out. What is missing is
the **learning step**: using entry features to predict which trades will hit the profit side.

The **confluence score** is a hand-built meta-label. The primary rule gives the side (e.g. a new 250-day high). The confluence
items decide whether to take it. `min_confluence_score: 6` out of 10 in `config/risk.yaml` is the skip threshold. A meta-labeling test of that is:
1. Take all trades from a primary rule (e.g. 52-Week v6).
2. Label each by outcome: R above 0, or the triple-barrier result.
3. Fit a small, regularised model (logistic regression, not a deep net) on entry features: `breadth(50)`, `rvol(20)`, `atr_pct`, distance from the
   200-day average. Fit on in-sample, check on out-of-sample once.
4. Hypothesis: the model's skip-or-take choice raises expectancy per trade and cuts drawdown without cutting the total gain. The measure
   that counts for Rassam is the demo-account return, so a filter that cuts trades but not return is fine, a filter that cuts return is not.
Risks: features known at the entry bar only (no lookahead); the gate counts, so every extra feature is a trial; fewer than 100 trades is
too few to fit anything.

## In Edgewise
- Function: `src/edgewise/quant/metalabel.py` (2026-12-10; was "not built"). The barriers are the exit block of the strategy YAML; trade files record the exit reason. The IDX test failed (section above), so no model file is wired into the scan.
- Who reads it: backtest validator (label outcomes by barrier, check the confluence score has predictive power), strategy-lab designer
  (state primary rule and meta-filter separately) and edge-critic (is the filter a fit to in-sample?), trade-planner (confluence score as the
  skip decision), research technicals not needed.

## Measured on IDX (2026-12-10, round 12)
Built as `src/edgewise/quant/metalabel.py` (labels, purged and embargoed walk-forward, L2 logistic, calibration, the
JSON model file; market-agnostic) and tested once with rules fixed before the run
(`scripts/research/idx_round12/PREREG.md`): the six alive IDX daily strategies pooled, 23 features at the signal bar
plus the strategy, walk-forward test years 2013-2026, take the top 60% by the model's probability.
On IDX the meta-model failed its pre-registered rule: +0.065R a trade and +3.8 win-rate points, but 30% less total R and a bootstrap interval that includes zero.
Detail: 4,436 out-of-sample trades; taken 2,770 at +0.600R and 39.0% wins against +0.535R and 35.2% for all; the
5th percentile of the month-block bootstrap of the difference is -0.018R; Brier 0.2265 against 0.2293 for the base
rate. The penalty chosen inside every training window was the strongest or second strongest (100 or 1000), so the
features carry little that a regularised model can use. No model file is wired. Tables:
[[2026-12-10 IDX round 12 meta-labeling, exits and new families]]; story: [[2026-12-10 IDX strategies round 12]].

## Sources
- López de Prado 2018 chapter 3 (table of contents): https://www.oreilly.com/library/view/advances-in-financial/9781119482086/c03.xhtml ; https://toc.uni.li/FLMF049641.pdf (checked 2026-11-27)
- Descriptions: https://hudsonthames.org/does-meta-labeling-add-to-signal-efficacy/ ; https://www.mql5.com/en/articles/18864 ; https://mlfinpy.readthedocs.io/en/latest/_sources/Labelling.rst.txt (checked 2026-11-27)
- `docs/strategy-dsl.md` exits section and `config/risk.yaml` (read 2026-11-27)
