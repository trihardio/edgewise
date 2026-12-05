---
type: moc
family: Quant
tags: [moc, quant]
updated: 2026-11-25
---
# Quant analysis: concept map

**Quant analysis** turns a trading idea into a rule a computer can run. The rule is then measured on data it was not
tuned on, with realistic costs, and the result is checked against luck. In Edgewise that loop is: strategy YAML (the DSL)
→ backtest with costs → in-sample vs out-of-sample → walk-forward → Monte Carlo → `config/risk.yaml → backtest_gates`
→ forward test. These notes are the maths underneath it.

| Note | What it gives you | Where Edgewise uses it |
|---|---|---|
| [[Probability and Statistics for Trading]] | Expectancy, distributions (fat tails, gamma, Poisson), significance, overfitting | Backtest stats, Monte Carlo, gates |
| [[Linear Algebra for Trading]] | Covariance, portfolio variance w′Σw, PCA, regression β | Correlation clusters in `risk.yaml`, portfolio risk |
| [[Calculus for Trading]] | Sensitivities (Greeks), Taylor expansion, optimisation (Kelly) | Sizing, option risk, gradient-free tuning |
| [[Stochastic Calculus for Trading]] | Brownian motion, Itô's lemma, GBM, volatility drag, Black-Scholes, delta hedging | Monte Carlo paths, volatility, options |
| [[Volatility Estimators]] | Close-to-close vs Parkinson, Garman-Klass, Rogers-Satchell, GK-YZ, Yang-Zhang: bias, efficiency, 20-day forecasts | `yz_vol` `gkyz_vol` `gk_vol` `rs_vol` `parkinson_vol` `hist_vol` in the DSL |
| [[Range Forecast]] | Tomorrow's high-low range from a HAR model on the daily range plus the implied-vol index; 80% band; all out of sample | `quant/range.py`, `portfolio/risk.py: range_size`, `python -m edgewise range` |
| [[Itô's Lemma]] | The full chain rule; drag, leveraged decay, expected-move bands, the VIX as a log contract, hedged P&L | `quant/vix.py`, `quant/gex.py` |
| [[VIX]] | Cboe methodology, handle table, variance risk premium, term structure, VVIX, IHSG link | Quant → Volatility tab, IDX Brief |
| [[VIX Decomposition]] | Cboe's six factors behind a VIX move (sticky strike, parallel shift, skew, convexity) | reading VIX spikes |
| [[Gamma Exposure (GEX)]] | Dealer gamma by strike, flip and walls; the evidence for and against | Quant → Volatility tab |
| [[CAPM and Beta]] | Beta, the security market line, Jensen's alpha, systematic vs residual risk; why beta and alpha are noisy | `quant/capm.py` (`rolling_capm`, `profile`) |
| [[Factor Models]] | Fama-French three and five factors, Carhart momentum; what can and cannot be built from free data | Reference; not built (no free factor series) |
| [[Low-Beta Anomaly]] | Flat SML, betting against beta, residual-volatility puzzle; measured on LQ45, Nasdaq-100 and 20 Binance alts | Reference; measurement says do not trade it |
| [[Cross-Sectional Momentum]] | 12-1 momentum (Jegadeesh-Titman), crashes, weaker in East Asia; measured, inconclusive | Reference; the screener's `relative_strength` is a different (20-bar) signal |
| [[Put-Call Ratio]] | Cboe put/call volume, trailing-rank extremes as a contrarian read; measured: no edge on SPY or QQQ | `quant/optionsflow.py`; reference |
| [[Options Flow]] | What free option data can and cannot show (no trade side); Deribit DVOL gives the size of BTC moves, not direction | `quant.options_book` (bots), context only |
| [[Implied Volatility Skew]] | SKEW index and 25-delta risk reversals; high SKEW did not precede deeper drawdowns | `quant/optionsflow.py`; reference |
| [[VIX Term Structure]] | VIX against VIX3M, backwardation and the first day back in contango; too few cases to judge | `quant/optionsflow.py`, `quant/vix.py` |
| [[Max Pain]] | The strike with the least option payout and the pinning idea; untested (no free open-interest history) | Reference |
| [[Yield Curve]] | 10y-3m and 10y-2y slope, inversion and re-steepening; a slow late-cycle flag, no 1-month edge on the S&P 500 | `quant.macro` (bots), context only |
| [[Real Yields and Gold]] | TIPS yield against gold; the link is same-day, not predictive | `quant.macro`, context only |
| [[Dollar and Emerging Markets]] | Broad dollar and USD/IDR against gold, BTC, IHSG and IDX banks; measured: no edge | `quant.macro`, context only |
| [[Liquidity and Credit]] | Net liquidity (Fed assets minus TGA minus reverse repo) and credit spreads; liquidity vs BTC same sign twice but underpowered | `quant.macro`, signals on trial |
| [[Valuation Ratios]] | P/E, P/B, EV/EBITDA, earnings yield; published evidence, untested here (no free point-in-time data) | Reference |
| [[Quality and Profitability]] | ROE, ROIC, gross profitability, F-score, accruals; published evidence, untested here | Reference |
| [[Earnings Surprise and Drift]] | Post-earnings drift; on 30 large Nasdaq names the surprise sign showed none | Reference; [[NASDAQ Gap Drift]] |
| [[Earnings Quality]] | Where the profit came from: operations, associates, one-off items; core P/E. Coded (`research.quality`), checked on VIVA against the audited figures; not backtestable with free data | Stock analysis tab, Research Analyst |
| [[Balance Sheet Stress]] | Liabilities against market value, owners' equity, debt-adjusted EV/EBITDA, years to repay, interest cover, Altman Z''. Coded; untested against returns | Stock analysis tab, Research Analyst |
| [[Bagger Readiness Score]] | Checklist score, 1 to 5 per dimension. A reading aid, never an entry reason | Stock analysis tab |
| [[Gordon Growth Valuation]] | Perpetuity value and how to audit one in a third-party report | Reference |
| [[Sector Contribution]] | Which IDX sectors and stocks move the index (top 5 stocks = 36% of daily variance); no next-day prediction out of sample | Quant tab Sectors, `quant.sectors` |
| [[Stochastic Models]] | Heston, GARCH, Merton jumps, Ornstein-Uhlenbeck fitted to live data, each with an out-of-sample check; SABR, local and rough volatility described | Quant → Stochastic tab; tools `quant.option_implied`, `quant.vol_outlook` (stops and size) |

## Measured facts these notes rest on (2026-11-24, `scripts/concept_figures.py`)
- BTC daily returns have **excess kurtosis 16.0**: 19 days beyond 4σ where a normal curve expects 0.21.
- Nine years of BTC's mean daily return have a **t-stat of only 1.30**: not significant at 5%.
- 8 large crypto coins: **one factor explains 83%** of daily variance; that is about 1.4 independent bets.
- Itô's volatility drag in real data: BTC's mean simple minus mean log return = 0.0613%/day vs σ²/2 = 0.0619%/day.
- A delta-hedged short call at 20% implied made money on 100% of paths at 16% realised vol and on 0.1% at 24%.
- VIX beat the S&P's next-month realised vol on 85% of days (1990–2026), by 4.0 points; 82% of days moved less than VIX/√252.
- VVIX above 150 marked climaxes, not sell-offs: the S&P rose over the next month 94% of the time (35 days, 2007–2026).
- Itô predicts 13.0%/yr volatility decay for TQQQ vs 3×QQQ; the actual gap was 18.3% (the rest is fees and financing).
- Pullbacks on BTC 4h do not cluster at Fibonacci levels ([[Fibonacci Retracement]]).

## Reading order
Probability first (it decides whether any result is real), then linear algebra (portfolios), then calculus,
then stochastic calculus.

## Statistical tests and anomalies (2026-11-27)
Notes added on 2026-11-27. Tests first, then the theory notes (written by another agent; some may still be drafts), then the data note. Plain rule: a test says "something is there", never "this makes money". Markets move differently, so measure each one before porting an edge.

**Statistical tests** (start at the hub)
- [[Time-Series Tests for Trading]]: the hub. Which test answers which question, and what a rejection means.
- [[Stationarity and Unit Roots]]: ADF. Does a series have an anchor to revert to?
- [[Autocorrelation and Ljung-Box]]: does yesterday predict today? Raw tests are fooled by volatility clustering, so scale returns first.
- [[Fat Tails and Jarque-Bera]]: how far from a bell curve. Excess kurtosis and skew.
- [[Variance Ratio and Hurst]]: trend, random walk or mean reversion at a given horizon.
- [[Cointegration and Pairs]]: two prices tied by a stable spread (Engle-Granger, Johansen).

**Theory and anomaly notes** (link targets; read each note for its own evidence)
- [[Short-Term Reversal]]: last month's losers tend to beat last month's winners (why 12-1 momentum skips a month).
- [[MAX Effect (Lottery Stocks)]]: stocks with an extreme best day in the past month tend to earn less afterwards (Bali, Cakici and Whitelaw, JFE 2011, abstract checked).
- [[Idiosyncratic Volatility Puzzle]]: stocks with high residual volatility have earned low returns.
- [[Amihud Illiquidity]]: a price-move-per-money-traded measure of stock illiquidity.
- [[52-Week High Anchoring]]: nearness to the 52-week high predicts returns (George and Hwang, JF 2004, per search results).
- [[Time-Series Momentum]]: an asset's own past return predicts its own future return.
- [[Volatility Targeting and Managed Portfolios]]: scale exposure down when volatility is high.
- [[Kelly Criterion]]: the bet size that maximises log growth, and why estimated inputs over-bet.
- [[Regime Switching Models]]: let the data pick calm and stormy states instead of fixed cut points.
- [[Fundamental Law of Active Management]]: skill and the number of independent bets together set the payoff.
- [[Deflated Sharpe Ratio and Backtest Overfitting]]: how many trials were run decides how good a Sharpe must be.
- [[Triple Barrier and Meta-Labeling]]: label trades by profit, stop and time barriers; a second model decides whether to take a signal.
- [[Kalman Filter for Trading]]: track a hidden, changing quantity such as a hedge ratio or a trend.
- [[High-Volume Return Premium]]: stocks with unusually high volume tend to rise over the next month (Gervais, Kaniel and Mingelgrin, JF 2001).
- [[Turn-of-the-Month Effect]]: returns around the turn of the month differ from the rest of the month.

**Data**
- [[Market Data Levels (L1 L2 L3)]]: what top-of-book, depth and order-by-order feeds contain, and which are free.

**Measured on IDX (research notes)**
- [[2026-11-27 Time-series tests on IDX]]: the six tests run on IDX stocks and the IHSG, and whether any gives the IDX strategies an edge.
- [[2026-11-27 Quant anomalies on IDX]]: the anomaly notes above tested on IDX (written by another agent; still being written).

Existing Quant notes now carry a `## Connections (2026-11-27)` section that links them to these.

## Added 2026-12-05 (round 9)
[[Merger Arbitrage]] · [[Convertible Arbitrage]] · [[Index Rebalancing Effect]] · [[Statistical Arbitrage]] · [[Volatility Arbitrage]] · [[Capital Structure Arbitrage]] · [[Value at Risk and Expected Shortfall]] · [[Maximum Drawdown and Time Under Water]] · [[Random Walk]]
