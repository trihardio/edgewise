---
type: concept
status: draft
family: Quant
aliases: ['Maximum Drawdown', 'Max Drawdown', 'MDD', 'Drawdown', 'Underwater curve', 'Time Under Water', 'Calmar ratio', 'Calmar', 'Ulcer index']
detector: edgewise.backtest.metrics:stats, underwater_days (max_drawdown_pct, max_underwater_days)
tags: [concept, quant, risk, drawdown, backtest-metrics]
source: claude
updated: 2026-12-05
---
# Maximum Drawdown and Time Under Water

## Definition
Take the account's equity E(t) at every bar. The **running peak** is P(t) = the highest E up to t. The **drawdown** is

DD(t) = E(t) / P(t) − 1

which is zero at a new high and negative below it. The **maximum drawdown** (MDD) is the worst of those values, shown
as a positive percentage: MDD = −min over t of DD(t). The **underwater curve** is DD(t) drawn over time.

**Time under water** is the length of a spell with DD below zero: from the bar of the peak to the bar when equity makes
a new high. The longest such spell is the number that matters most for patience. A spell that has not ended at the last
bar counts up to the last bar.

Related ratios:
- **Calmar ratio** = annual return (CAGR) / MDD. Usually computed over the last three years (Young, 1991: unverified).
- **Recovery factor** = net profit / MDD.
- **Ulcer index** = sqrt(mean of DD(t)²). It counts how deep and how long, not only the worst point (Martin and McCann,
  1989: unverified).
- Recovery arithmetic: a loss of x needs a gain of 1 / (1 − x) − 1 to get back. A 25% drawdown needs +33.3%.

## Objective detection rule
Causal on the equity curve, marked to market at every bar:
1. Running peak = cumulative maximum of equity. DD(t) = E(t) / peak(t) − 1.
2. MDD = −min DD. Depth at the decision bar is DD(t) itself and uses no later data.
3. A spell starts at a peak bar and ends at the next bar with equity at or above that peak. It needs at least one bar
   below the peak.
4. Time under water = the end minus the start, in calendar days from the index dates (or in bars without dates).
   Longest spell = maximum over spells.
5. A rule that stops trading after a drawdown limit may use DD(t) at bar t. It may not use the final MDD of the test.

## Parameters
Bar frequency of the equity curve, mark-to-market or closed-trade equity, percentage or absolute drawdown, the sample
window (full history, last 3 years), the limit.

## Variants and where schools disagree
- **Which depth.** The single worst drawdown is one observation and unstable. Some prefer the average of the worst
  few (Sterling ratio), or the Ulcer index. Others keep MDD because it is what an account holder feels.
- **A bound from simulation.** Reshuffle or resample the trades and read the 95th percentile of MDD, as the Monte Carlo
  gate does, instead of trusting the single historical path.
- **Expected MDD of a random walk.** Magdon-Ismail, Atiya, Pratap and Abu-Mostafa (2004) give the distribution of the
  maximum drawdown of a Brownian motion with drift. As the horizon T grows, the expected value grows like log T for
  positive drift, like sqrt(T) for zero drift and linearly for negative drift (abstract). For zero drift the constant is
  sqrt(pi / 2) x sigma x sqrt(T), about 1.2533 x sigma x sqrt(T) (the constant is recalled from the paper: unverified;
  a simulation of 20,000 paths with 4,000 steps run while writing this note gave 1.235 with a standard error of 0.004,
  slightly low as expected when a path is checked at discrete steps, not saved in the repo).

## Pitfalls
- **It depends on the length of the sample.** MDD can only grow as more history is added. A 10-year backtest shows a
  smaller worst drawdown than the same strategy over 30 years. Compare MDDs only over equal windows.
- **It is one path.** The order of trades produced it. A different order of the same trades gives a different MDD.
- **It says nothing about duration.** Two curves with a 20% MDD can differ: one recovers in three months, the other
  takes four years. That is what time under water adds.
- **Closed-trade equity hides open losses.** Use equity marked to market at each bar.
- **Bar size matters.** An hourly curve sees intraday dips that a daily curve misses.
- **Leverage scales it.** A fixed-fraction position with leverage raises MDD about in proportion. Compare strategies at
  the same risk per trade.
- **Low exposure flatters it.** A strategy that is in the market 10% of the time has long flat stretches. Those count as
  time under water if equity stays below the old peak, but its drawdown is shallow because little capital was at
  risk. Read it beside exposure.
- **Shuffle-based drawdown bounds can be too low.** See In Lemma.

## Data required
Equity or P&L per bar with dates, marked to market. For a bound, the list of trades with their R multiples.

## In Lemma
**Shown:** Quant → Risk (round 9), for any Quant asset or IDX stock, from `src/edgewise/quant/risk.py`.

- **Gate.** `config/risk.yaml → backtest_gates.max_drawdown_pct: 25` is checked on the out-of-sample statistics
  (`backtest/metrics.py`, `gates()`). A second gate caps the Monte Carlo 95th percentile drawdown
  at `monte_carlo_dd95_max_pct: 35` (`backtest/montecarlo.py`). Example: crypto relative-value finalist F2 had a drawdown of 29.9%, which fails the
  25% gate and caps its grade at C ([[2026-12-04 Crypto strategies round 7, new sources]], edge critic).
- **Computed.** `max_drawdown_pct` = 100 x the minimum of equity / running peak − 1, on the per-bar marked equity curve.
  `max_underwater_days` (**added 2026-12-05**, see [[2026-12-05 Quant concepts round 9]]) = the longest spell below a prior
  peak, from the peak to the recovery (or the last bar), in days. It shows in the backtest report ("Longest time under
  water (days)") and in the Tests view. No Calmar ratio is computed (searched `metrics.py` on 2026-12-05); `cagr_pct`
  and `max_drawdown_pct` are both there, so it is one division.
- **The shuffle bound is not enough.** In [[2026-11-27 Time-series tests on IDX]], question 5, the trade-order shuffle
  (1% risk per trade, compounded) put the 95th percentile drawdown below the real-order drawdown for five strategies,
  including 52-Week High Hold Alt v3 (real 38.9%, shuffle 95th percentile 28.9%), Elliott Wave 3 v8 (57.1% against 47.5%)
  and Foreign Accumulation (50.9% against 30.7%). Trades cluster in calendar time, so a bad market leg gives many losers
  in a row. Read the block-bootstrap figure and treat even that as a floor.
- Loss tails of single bars are in [[Value at Risk and Expected Shortfall]].

## Sources (checked 2026-12-05)
- Magdon-Ismail, M., Atiya, A. F., Pratap, A. and Abu-Mostafa, Y. S. (2004). On the maximum drawdown of a Brownian
  motion. *Journal of Applied Probability* 41(1), 147-161. https://authors.library.caltech.edu/records/nx99z-mnz54
  (abstract read; the full text was not).
- The companion article, Magdon-Ismail and Atiya (2004), Maximum drawdown, *Risk* 17(10), is cited as a practical
  summary (seen only as a reference: unverified).
- Young, T. W. (1991) on the Calmar ratio and Martin, P. and McCann, B. (1989) on the Ulcer index are the usual
  originators (unverified: not located).

## Links
[[Value at Risk and Expected Shortfall]] · [[Kelly Criterion]] · [[Volatility Targeting and Managed Portfolios]] ·
[[Deflated Sharpe Ratio and Backtest Overfitting]] · [[Probability and Statistics for Trading]] ·
[[Random Walk]] · [[Time-Series Tests for Trading]] · [[Quant]]
