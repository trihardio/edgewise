---
type: concept
status: draft
family: Quant
aliases: ['Take profit', 'Trailing exit', 'Time stop', 'Partial profit', 'Scaling out', 'Disposition effect', 'Break-even win rate', 'Win rate vs payoff']
detector: none yet (exit variants X0 to X4 below are backtest options)
tags: [concept, quant, exits, trend-following, behavioural, idx]
source: claude
updated: 2026-12-05
---
# Profit Taking and Exit Types

## Definition
Four ways to leave a winning trade:
- **Trailing exit:** the stop follows price up (for example the highest close since entry minus k x ATR) and the trade ends when it is hit.
- **Fixed target:** sell at a set price or a multiple of the initial risk (m x R).
- **Time exit:** sell after N sessions, or if the trade has not reached +x R by session N.
- **Partial exit (scaling out):** sell a fraction at a first target and manage the rest with another rule.

## What the evidence says
### The arithmetic that links win rate and payoff
- **Break-even win rate.** With average win `b` R, a loss of 1R on a stop-out and a cost of `c` R per trade, expectancy is
  `p*b - (1-p) - c`. It is zero at `p = (1 + c) / (1 + b)`. Before costs: win rate 22% needs `b` of 3.55R, 30% needs 2.33R, 41% needs 1.44R,
  60% needs 0.67R. (Arithmetic, no source needed.)
- **Zero edge means zero expectancy for any stop and target pair.** For a price that is a martingale, the chance of hitting +b before -1 is
  `1 / (1 + b)`, so expectancy is zero whatever b is. A small target gives a high win rate and a rare large loss. A high win rate on its own is
  therefore not evidence of an edge.
- **Potters and Bouchaud (2005)**, "Trend followers lose more often than they gain", arXiv physics/0508104. They solve a simple trend-following
  model exactly on a random walk. The average gain per trade is exactly zero, the profit-per-trade distribution is skewed like an option
  payoff, and the fraction of winning trades falls as volatility rises. Their conclusion: the winning fraction says nothing about whether
  the strategy is reliable; it shows the trading style. (The two win-rate values were stripped from the HTML I read.)
- **Carr and López de Prado (2014)**, arXiv 1408.1159. Optimal stop and profit-taking levels depend on the price process. They show optimal
  rules for a discrete Ornstein-Uhlenbeck process and warn that searching these levels by backtest overfits.
- **Practical consequence.** To have a high win rate and a profit, a strategy needs a real edge, plus an exit that does not cut the winners.

### Disposition effect
- **Shefrin and Statman (1985)**, "The disposition to sell winners too early and ride losers too long: theory and evidence", *Journal of
  Finance* 40(3), 777-790. Names the pattern, with a prospect-theory account.
- **Odean (1998)**, "Are investors reluctant to realize their losses?", *Journal of Finance* 53(5), 1775-1798. Records of 10,000 accounts at a
  large discount brokerage. Investors realise winners more readily than losers. This is not explained by rebalancing or by trading costs of
  low-priced stocks, and it is not justified by later performance. Tax selling shows in December. I did not verify the size of the
  later-return gap (unverified).
- These papers are about investor behaviour. They do not test a partial profit rule. They do support one practical point: a deep, unplanned
  drawdown in a held loser is the disposition effect at work, which a fixed stop is meant to prevent.

### Fixed target against trailing exit (practitioner tests, each one system)
- **StockCharts SystemTrader, Arthur Hill (2017)**, moving-average crossover: the profit target gave the higher compound return and a much
  higher win rate; the trailing stop gave the better average gain to average loss (summary seen in search results; the page was not read in full).
- **BuildAlpha (updated 2026-11-26)**, moving-average crossover, 205 trades: a 2 ATR trailing stop raised win rate (51.2% against 48.3% with no stop)
  and profit-to-drawdown (7.15 against 5.14) but net profit was lower ($20,193 against $36,525).
- **Tradeify (2026-11-16)**, 50-session breakout, 504 trades on 12 futures markets: 27.8% won; 308 trades ended at the initial stop after a
  median 11.5 sessions; winners held 82 sessions on average and trades above 3R about 120. Most of the profit came from 45 trades.
- No source found that compares trailing, fixed-target and time exits on **random entries** with identical rules, which is the clean test.

### Partial profit-taking
- No peer-reviewed study found. Blog tests agree on the shape: win rate rises and average win shrinks.
- **Adrian Reid (Substack, 2026-03-02)**, one systematic trend system: every partial-profit combination tested lowered total return against the
  base system; base MAR ratio 0.52; one outlier (75% target, 100% position reduction) was the only combination with a better MAR. Data and
  period were not stated in the part I read.
- A forex-broker article reports expectancy rising from 0.06R to 0.095R with partial targets in day trading, with no tests of significance (unverified).
- Reading of the evidence: partials reshape the distribution (smoother curve, higher win rate) at some cost in expectancy for trend systems.

### Time exits
- No academic or practitioner study of time stops in trend following was found. The Edgewise measurement that time-stop exits are the biggest
  winners has no outside check here.

## Objective rule a backtest could code
Same entries for every variant. Signals and stops use closed bars only.
- **X0 trailing:** `stop = max(stop, highest_close_since_entry - k * ATR)`, evaluated at each close, active the next session.
- **X1 fixed target:** limit sell at `fill + m * R` (m = 1, 2, 3, 4) with the initial stop; if both are touched in one daily bar, count the stop first.
- **X2 time exit:** exit at the open after session N (N = 10, 20, 40, 60); optional rule: exit at N if close below `fill + x * R`.
- **X3 partial:** sell fraction f (0.25, 0.5) at `fill + m * R`, trail the rest by X0; move the stop to the fill after the partial (X4).
- Report per variant: win rate, average win and loss in R, profit factor, max drawdown, average holding days, compound return at fixed
  fractional risk net of costs, and **return per capital-day** (the owner's swing holds are 6 months at most). Add `capture = realised R / MFE R`.

## Parameters
| Name | Default | Notes |
|---|---|---|
| k (trail ATR multiple) | current strategy value | test k and the initial stop width apart |
| m (target in R) | 1 to 4 | no default; the arithmetic above sets the win rate needed |
| N (time exit) | 10 to 60 sessions | swing hold limit is about 6 months |
| f (partial fraction) | 0.25 to 0.5 | |
| costs | per `config/markets.yaml` | tick and fee costs rise with trade count |

## Pitfalls
- "Winners give back a median 2R from the peak" is hindsight: the peak is known only afterwards. Judge exit rules that run in real time.
- A higher win rate from an earlier exit is the same trade with a smaller average win. Check profit factor and compound return.
- Fixed targets on IDX: a stock that gaps through the target fills at the open price, which helps the seller; a stock locked at its upper limit
  may not fill a sell at all. See [[IDX]].
- Many exit settings multiply trials. Log the count ([[Deflated Sharpe Ratio and Backtest Overfitting]]).

## What this means for Edgewise
A win rate of 60% with a trend strategy's payoff is not available by exit design alone: at 22% to 41% wins the average win must be 1.4R to 3.6R
to break even, and a target near 1R would push win rate toward 50% with the same zero-edge expectancy (Potters and Bouchaud). The measured
fact that time-stop exits are the biggest winners is not contradicted by anything found, but it is also not backed. The tests that fit the
evidence gap are X0 against X2 against X3 on identical entries, ranked by return per capital-day, and a random-entry control using the same
exits. Partial profits should be expected to lift win rate and lower expectancy, so they only fit the owner's wish for fewer deep drawdowns,
not for more profit. Related: [[Stop-Loss Placement and Width]], [[Triple Barrier and Meta-Labeling]], [[Kelly Criterion]], [[Scale-In and Stop on Close]].

## Sources
- Potters and Bouchaud 2005: https://arxiv.org/abs/physics/0508104 ; https://arxiv.org/html/physics/0508104v1 (abstract and conclusion read 2026-12-05)
- Carr and López de Prado 2014: https://arxiv.org/abs/1408.1159 (abstract read)
- Shefrin and Statman 1985: https://econbiz.de/Record/the-disposition-to-sell-winners-too-early-and-ride-losers-too-long-theory-and-evidence-shefrin-hersh/10005686956 (record only)
- Odean 1998: https://faculty.haas.berkeley.edu/odean/papers/disposition/disposition.html (abstract read) ; CFA Institute digest https://rpc.cfainstitute.org/research/cfa-digest/1999/05/are-investors-reluctant-to-realize-their-losses-digest-summary
- StockCharts, SystemTrader: https://stockcharts.com/articles/arthurhill/2017/05/systemtrader---trailing-stops-versus-profit-targets-for-a-moving-average-crossover-system.html (search summary only)
- BuildAlpha: https://www.buildalpha.com/stop-losses-complete-guide/ ; Tradeify: https://tradeify.co/education/trend-following (read 2026-12-05)
- Reid: https://enlightenedstocktrading.substack.com/p/is-taking-partial-profits-in-trend (read 2026-12-05)
