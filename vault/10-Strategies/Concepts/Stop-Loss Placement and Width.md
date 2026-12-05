---
type: concept
status: draft
family: Quant
aliases: ['Stop width', 'Stop distance', 'Tight vs wide stops', 'Maximum adverse excursion', 'MAE', 'ATR stop']
detector: none yet (a per-trade `mae_r` column in the backtest trade log would feed the analysis; not checked whether it exists)
tags: [concept, quant, risk, stops, exits, trend-following, idx]
source: claude
updated: 2026-12-05
---
# Stop-Loss Placement and Width

## Definition
The stop is the price at which a trade is closed at a loss. Two choices matter: **where** (a level from structure, or a distance
from the fill such as k x ATR) and **how wide** (k). Width sets three things at once: how often the stop is hit (win rate), how big
one R is in price terms, and how large the position is for a fixed risk per trade.

**Maximum adverse excursion (MAE)** is the largest move against the position between entry and exit, per trade. **MFE** is the same
for the move in favour. Sweeney's idea is to plot MAE for winners and losers and put the stop where the two groups separate.

## What the evidence says
### Academic
- **Kaminski and Lo (2014)**, "When do stop-loss rules stop losses?", *Journal of Financial Markets* 18, 234-254. They derive the
  effect of a stop-loss on expected return and volatility. Under a random walk a simple stop always lowers expected return. With
  momentum (serial correlation) a stop can add value. The working paper (SIFR report 63, 2008) tested US equities against long-term
  bonds on monthly data, January 1950 to December 2004: certain rules added 50 to 100 basis points a month during stop-out periods. The
  2014 abstract uses daily index futures and says that at longer sampling frequencies certain policies can raise expected return while
  cutting volatility a lot. The tests are on index-level buy-and-hold, not single-stock trend entries.
  Sources read: RePEc abstracts (the MIT DSpace PDF refused the request with HTTP 429, so the full text was not read).
- **Lo and Remorov (2017)**, "Stop-loss strategies with serial correlation, regime switching, and transaction costs", *Journal of
  Financial Markets* 34, 1-15. From the abstract as summarised in search results (full text not read): for a large sample of US stocks,
  tight stops tend to underperform buy-and-hold because of trading costs. Outperformance is possible for stocks with enough serial
  correlation. Downside reduction exists but is not large.
- **CXO Advisory** (2015-12-11, practitioner summary of a study of this kind; the part of the page read does not name the paper): US stocks
  1964 to 2014. Wide 10-day stop-losses matched buy-and-hold on a risk-adjusted basis by cutting downside volatility. Tight daily stops
  lowered returns, mostly from trading costs and negative stock return autocorrelation.
- **Lei and Li (2009)**, "The value of stop loss strategies", *Financial Services Review* 18(1). Individual common stocks. Stops
  neither reduced nor increased losses against buy-and-hold once future paths are simulated. One stop mechanism did cut risk. Their
  reading: the value of stops comes largely from risk reduction, not from higher return. Abstract read; body not read.
- **Han, Zhou and Zhu (SSRN working paper, 2014 draft, revised 2016)**, "Taming momentum crashes: a simple stop-loss strategy".
  A stop inside the month on the stocks of a long-short momentum portfolio. At a 10% stop, 1926 to 2013, the worst monthly loss fell from
  -49.79% to -11.36% (equal-weighted) and from -64.97% to -23.28% (value-weighted), as quoted from the abstract by a secondary site. A CXO
  summary of the later version gives a 15% stop: average monthly return 0.99% to 1.93%, Sharpe 0.17 to 0.40, worst month -49.8% to -17.4%,
  **gross of trading costs**. CXO flags data-snooping risk and high turnover. I found no journal publication. The Alpha Architect page
  refused scripts, so its text was not used.
- **Carr and López de Prado (2014)**, arXiv 1408.1159, "Determining optimal trading rules without backtesting". Calibrating a stop and
  target by backtest search contributes to overfitting. They show optimal stop and target pairs exist for prices following a discrete
  Ornstein-Uhlenbeck process and propose finding them without a backtest. For a trend-following stop the point is practical: every
  width tried is a trial (see [[Deflated Sharpe Ratio and Backtest Overfitting]]).

### Practitioner (data shown, not peer reviewed)
- **Sweeney, *Maximum Adverse Excursion: Analyzing Price Fluctuations for Trading Management*** (Wiley; the publisher listing gives
  January 1997). The contents list has "Defining Max Adverse Excursion", "Displaying MAE", "Defining Profit by Bin", "Impact of Volatility
  Changes" and "Trading Management". I could not read the book. A secondary TradingView description says winners draw down less than
  losers before they resolve (unverified). That matches what Edgewise measured on its own IDX trades.
- **Wilcox and Crittenden (2005)**, "Does trend following work on stocks?" (*The Technical Analyst*; read through summaries, the PDF could not
  be parsed here). Entry at the next open after an all-time high; exit at the next open after a **10 ATR** trailing stop is breached; over
  18,000 trades in 22 years; round-trip cost 0.5%; returns strongly right-skewed. A review of the paper says they tested 8 to 12 ATR and
  that lower ATR (tighter stops) gave slightly lower win rates and slightly higher win/loss ratios.
- **Tradeify education page** (updated 2026-11-16): a 50-session breakout on 12 futures markets over ten years, in-sample, one rule.
  Initial stop 1 / 1.5 / 2 / 3 ATR gave win rate 17.8 / 23.3 / 27.8 / 34.7%, average win 5.80 / 3.97 / 2.93 / 1.93R, profit factor
  1.23 / 1.22 / 1.19 / 1.20 and max drawdown 94.7 / 60.2 / 56.0 / 29.5R. The page itself warns that R changes size between rows, so profit
  factor and drawdown are the fair comparison. Profit factor was flat; drawdown fell with a wider stop.
- **BuildAlpha, Bergstrom** (updated 2026-11-26; vendor of backtest software): a moving-average crossover, 205 trades, 2006 to mid-2022.
  Win rate was 18.5% with a 1% stop, 33.7% with a 2% stop and 48.3% with no stop. Net profit was $6,575, $18,838 and $36,525. A 2 ATR trailing
  stop had the best profit-to-drawdown ratio (7.15 against 5.14 with no stop) but lower net profit than no stop ($20,193 against $36,525).

### What a tighter stop does (arithmetic, not data)
- Win rate falls, because more trades touch the stop before the trend pays.
- One R is a smaller price distance, so the same price move is more R. **R-expectancy is not comparable across stop widths.** Compare
  profit factor, drawdown, or compound return at a fixed risk per trade.
- Position size for fixed risk is `risk money / stop distance`. A stop half as wide means twice the shares.
- Costs in R rise as the stop narrows: `cost in R = round-trip cost % / stop %`. Example with the 1.3% round trip measured in [[IDX]]:
  a 3% stop costs 0.43R, a 9% stop costs 0.14R.
- A gap through the stop costs `gap % / stop %` in R. The same 7% gap is 2.3R on a 3% stop and 0.8R on a 9% stop.
- Break-even win rate, with average win `b` R, stop-out loss 1R and cost `c` R: `p = (1 + c) / (1 + b)`. At 30% wins, `b` must
  be above 2.33R before costs. See [[Profit Taking and Exit Types]].

## Objective rule a backtest could code
No lookahead: ATR and levels use bars closed at the signal bar.
1. `stop = fill - k * ATR(n)` with ATR at the signal bar close. For a trailing stop, `stop = max(stop, highest_close_since_entry - k * ATR)`
   evaluated at each close and active from the next session. Never lower the stop.
2. Daily-bar trigger: the stop is hit if `low <= stop`. Fill at `min(open, stop)`, so an opening gap fills at the open. Round the stop
   down to the tick grid. On IDX apply the lower-limit rules in [[IDX]] (a stock locked at its lower limit cannot be sold).
3. Width study: hold entries fixed and vary only `k` in {1.5, 2, 3, 4, 5, 6}. Report per `k`: win rate, average win and loss in R,
   profit factor, max drawdown, average holding time, and compound return with a fixed fraction of equity risked per trade, net of costs.
   Fit on the design years, then judge on held-out years.
4. MAE analysis: `mae_r = (fill - min(low from fill to exit)) / initial_risk`, computed at exit and used for analysis only. Setting a stop
   from the MAE of winners and applying it to the same sample is lookahead. Use it to form a hypothesis, then test on new data.
5. Candidate rule to test, derived from the measured facts and not from a cited source: exit if the position closes more than
   0.25R below the fill within the first 5 sessions. It cuts the trades that dip (win 10% to 31% in the measured data) and it also cuts
   the ones that would have recovered. Whether it pays is open.

## Parameters
| Name | Default | Notes |
|---|---|---|
| k (ATR multiple) | 3 (current IDX strategies) | published stock trend work uses up to 10; grid 1.5 to 6 |
| n (ATR length) | 14 | check against the strategy's own setting |
| trigger | intraday low | alternative: close below stop, see [[Scale-In and Stop on Close]] |
| gap rule | fill at open if open below stop | required for realistic losses |
| risk per trade | fixed fraction of equity | needed for fair width comparison |

## Pitfalls
- Comparing R-expectancy across widths hides the size change.
- MAE from winners only looks backward. A trade that has dipped is not yet known to be a loser.
- A stop on a level (swing low) cannot always be coded without lookahead. Use confirmed pivots only ([[Liquidity Sweep]]).
- Tight-stop gains in the papers are for monthly momentum portfolios or index buy-and-hold, with costs often ignored. They do not
  transfer to single-stock daily entries.
- Stop width is a tuned parameter: log how many widths were tried.

## What this means for Edgewise
The published evidence points the same way as the measured data. Tighter stops lower the win rate, profit factor stays about flat
where both are shown (Tradeify, BuildAlpha), and costs punish tight stops in US stock tests (Lo and Remorov). Nothing found supports a
smaller stop as a way to earn more per trade; the stop-loss gains in the papers are risk reduction and crash protection. The 3 ATR stop
is tight next to the 10 ATR used in published stock trend work, so the open test is a width grid from 3 up to 6 or more on the IDX
entries, judged by profit factor, drawdown and compound return rather than R. If winners and losers separate by early drawdown, an
early-failure exit (item 5) is the testable form of the owner's "enter too early" feeling.

## Sources
- Kaminski and Lo 2014: https://econpapers.repec.org/RePEc:eee:finmar:v:18:y:2014:i:c:p:234-254 ; working paper https://ideas.repec.org/p/hhs/sifrwp/0063.html (abstracts read 2026-12-05)
- Lo and Remorov 2017: https://dspace.mit.edu/handle/1721.1/107017 (record seen in search only)
- CXO Advisory, stop-losses on stock positions: https://www.cxoadvisory.com/equity-premium/stop-losses-on-stock-positions-in-depth/ (read 2026-12-05)
- Lei and Li 2009: https://openjournals.libs.uga.edu/fsr/article/view/4933 (abstract read 2026-12-05)
- Han, Zhou and Zhu: summary https://www.cxoadvisory.com/technical-trading/stop-losses-to-avoid-stock-momentum-crashes/ (read 2026-12-05); abstract numbers quoted via search results from https://alphaarchitect.com/taming-the-momentum-roller-coaster-fact-or-fiction/ (page refused scripts)
- Carr and López de Prado 2014: https://arxiv.org/abs/1408.1159 (abstract read)
- Sweeney: https://www.wiley-vch.de/en/areas-interest/finance-economics-law/maximum-adverse-excursion-978-0-471-14152-5 (contents list read)
- Wilcox and Crittenden 2005: PDF https://www.cis.upenn.edu/~mkearns/finread/trend.pdf (not parsed); review https://adiscountedview.blogspot.com/2016/04/research-review-does-trend-following.html (read 2026-12-05)
- Tradeify: https://tradeify.co/education/trend-following (read 2026-12-05)
- BuildAlpha: https://www.buildalpha.com/stop-losses-complete-guide/ (read 2026-12-05)
- Related notes: [[Triple Barrier and Meta-Labeling]], [[Time-Series Momentum]], [[Volatility Estimators]], [[Support and Resistance]]
