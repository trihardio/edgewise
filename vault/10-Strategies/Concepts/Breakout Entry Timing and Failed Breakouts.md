---
type: concept
status: draft
family: Quant
aliases: ['Breakout entry', 'Buy the breakout or wait', 'Pullback entry', 'Throwback', 'Retest entry', 'Follow-through', 'Failed breakout']
detector: none yet (entry variants E0 to E4 below are backtest options, not detectors)
tags: [concept, quant, entry, breakout, limit-order, idx]
source: claude
updated: 2026-12-05
---
# Breakout Entry Timing and Failed Breakouts

## Definition
A breakout is a close above the highest close of the last N sessions (N = 250 gives the 52-week high). Five ways to enter:
- **E0** buy at the next open after the signal close.
- **E1** buy at the signal close (needs a decision before the close; on IDX the close is set by an auction).
- **E2** wait for a pullback and buy with a limit order at or near the broken level.
- **E3** wait for the breakout to hold (follow-through): buy only after h closes at or above the level.
- **E4** wait for a pullback for at most m sessions, then buy at market if none came (a clock on the wait).

## What the evidence says
### Why a new high carries information
- **George and Hwang (2004)**, "The 52-week high and momentum investing", *Journal of Finance* 59(5), 2145-2176. Nearness to the
  52-week high explains a large part of momentum profits and beats past returns, individual and industry, as a forecaster. The
  forecasts do not reverse in the long run. US data 1963 to 2001 (per summaries). I could not read the profit table, so no effect size is
  quoted. The paper ranks stocks by nearness. It does not test how to enter after a break. See [[52-Week High Anchoring]].
- **Huddart, Lang and Yetman (2009)**, *Management Science* 55(1), 16-31. Volume spikes in the week price crosses a 52-week high or low,
  stays high for several weeks, then fades. A CXO summary (2008-09-15) reports that for the smallest quartile of stocks the average
  four-factor abnormal return in the next week was about 0.6% after crossing a high and about 5% after crossing a low (2,000 stocks,
  November 1982 to December 2006). I did not check these figures against the paper (unverified).
- **Brock, Lakonishok and LeBaron (1992)**, *Journal of Finance* 47(5), 1731-1764. Moving-average and trading-range-break rules on the Dow
  Jones index 1897 to 1986. Buy signals earned more than sell signals, and the returns did not fit random walk, AR(1), GARCH-M or
  EGARCH nulls. This supports trend entries as a class. It does not compare entry timing.

### Pullback and failure statistics (practitioner, chart patterns)
- **Bulkowski** (self-published, *Encyclopedia of Chart Patterns*; the data are chart-pattern breakouts, with pattern definitions that
  involve judgement). A Trading Markets article quoting him: of 10,878 patterns, 56% pulled back to the breakout price or pattern
  boundary within 30 days, so 44% did not. A pullback takes about three days to reach bottom, the average decline is about 9%, and the
  return to the breakout price takes about ten more days. 14% of throwbacks keep falling below the pattern bottom. When breakout
  volume is above its 30-day average, throwbacks happen 70% of the time. A TradingView post citing thepatternsite.com gives 58% of
  10,305 upward breakouts with a throwback (secondary, unverified).
- Bulkowski's trend page defines a **failure** as a move of less than 5% from the breakout price followed by a reverse of more than
  20%. It counts failures after upward breakouts (260 with three or fewer consecutive higher closes, 139 with more) and reports that long
  runs into the breakout are followed by fewer failures and fewer pullbacks. It gives counts, not a failure rate, in the text I read.

### Waiting for the pullback, one large test
- **Long Trend / YX Insights Substack** (one author, undated 2026, not peer reviewed). Breakout = a close above every close of the
  previous three months, every breakout since 2010 in his coverage universe: 5,224 breakouts across 193 tickers. Buyer one buys the
  breakout close. Buyer two waits until price comes within 3% of the 50-day average and buys that day; a pullback that never comes
  counts against buyer two. Both sell at the same close when the episode ends. Waiting beat chasing on 57.3% of trades and was
  0.9 points ahead at the median, yet it was 4.4 points behind on the mean (5.35 points weighting each ticker equally). Waiting lost in
  all 27 variants he ran (9 pullback definitions x 3 breakout definitions). When waiting won it won 5.0 points on average; when it lost it
  lost 17.0. His explanation: the 50-day average keeps rising while you wait. He claims a 20-day limit on the wait recovers about 40% of
  the loss. The "episode end" exit is not a trend strategy's trailing exit, so treat the size as indicative only (unverified).
- This fits the Edgewise measurement: a pullback limit order is filled mostly on the trades that were going to fail, and skips the ones
  that ran.

### Adverse selection of limit orders
- **Handa and Schwartz (1996)**, "Limit order trading", *Journal of Finance* 51(5), 1835-1861. A limit order has two risks: an
  adverse information event can trigger an unwanted fill, and favourable news can leave a wanted order unfilled. Their tests suggest limit
  orders beat market orders for traders with balanced portfolios. That is a liquidity-trading setting, not a signal-driven momentum entry.
- **Hollifield, Miller and Sandås** (CEPR discussion paper 2843, Stockholm Stock Exchange data): limit orders carry a winner's curse and
  a trade-off between price, probability of execution and the winner's-curse risk. I read the abstract summary only.
- A blog claim that retest entries win 62% against 48% for enter-on-break (1,200 breakouts) has no named source or method. Not used.

## Objective rule a backtest could code
Signal on bar t (close above the highest close of the prior N sessions, level `L = highest close of bars t-N to t-1`, known at t-1).
- **E0:** fill at open of t+1.
- **E2:** limit buy at `L + d * ATR` (d from 0 to 0.5) good for m sessions from t+1. Fill if `low <= limit`. If `open <= limit` fill at the open,
  else at the limit. Count a cancelled order as a no-trade and keep its **R if it had been bought at E0**, so the cost of missed winners is visible.
- **E3:** after h closes at or above L (h = 2, 3), buy at the next open. The stop stays tied to the original signal.
- **E4:** E2 for m sessions, then E0 on the next open.
- Judge every variant **per signal**, not per fill. Report fill rate, average R per signal, win rate per signal, and the average R of the unfilled signals.
- Hold the stop in price terms equal across variants, or state clearly which is used (a better fill then raises R).

## Parameters
| Name | Default | Notes |
|---|---|---|
| N (breakout length) | 250 (52-week), also 55 and 20 | match the strategy under test |
| d (limit offset, ATR) | 0 to 0.5 | 0 buys exactly at the level |
| m (max wait, sessions) | 5, 10, 20 | Bulkowski: pullbacks take about 10 days; the Substack clock is 20 |
| h (hold closes) | 2, 3 | E3 only |

## Pitfalls
- Any statement of the form "trades that pulled back and held did well" is conditioned on the future path. A live rule cannot select them.
- Per-fill statistics make a pullback entry look better, because the unfilled winners drop out of the sample.
- On gap days the limit fills at the open, not at the limit.
- IDX: if the breakout day closes at its upper limit (ARA), the next-day buy cannot be assumed filled. See [[IDX]], section 2026-12-05.
- Pattern statistics (Bulkowski) use chart patterns, not 250-day highs. Do not treat 56% as the pullback rate for Edgewise entries; measure it.

## What this means for Edgewise
The one large test found (a single-author Substack) agrees with the measured IDX result: waiting wins more often but loses more on
average, because the trades that never pull back are the big winners. Bulkowski's counts add the size of the miss: in his chart-pattern
data 44% of breakouts did not return to the level within 30 days, so a limit at the level would skip close to half the signals. Neither
source shows that the trades that do pull back are weaker; the Edgewise measurement does. Published academic work backs buying near
new highs (George and Hwang) but has no test of entry timing after the break. The test worth running is E4, a wait with a clock,
compared per signal with E0. A limit order should not be expected to improve win rate and expectancy together, because the fills it
gets are adversely selected. Related: [[Breakout Retest Discount]], [[Untested Area After Breakout]], [[Liquidity Sweep]].

## Sources
- George and Hwang 2004 (abstract summaries): https://academicnewsletter.sufe.edu.cn/info/361244 ; paper PDF https://www.bauer.uh.edu/tgeorge/papers/gh5-paper.pdf (not parsable here)
- Huddart, Lang and Yetman 2009: https://econpapers.repec.org/RePEc:inm:ormnsc:v:55:y:2009:i:1:p:16-31 ; CXO summary https://www.cxoadvisory.com/technical-trading/trading-after-52-week-highs-and-lows/ (read 2026-12-05)
- Brock, Lakonishok and LeBaron 1992: https://econpapers.repec.org/RePEc:bla:jfinan:v:47:y:1992:i:5:p:1731-64
- Bulkowski, via Trading Markets: https://tradingmarkets.com/recent/two_patterns_you_never_heard_of_throwbacks_and_pullbacks-676785 ; thepatternsite trend page https://www.thepatternsite.com/tptrends.html (both read 2026-12-05)
- Long Trend Substack: https://thelongtrend.substack.com/p/should-i-buy-the-breakout-or-wait ; mirror https://www.yxinsights.com/p/should-you-buy-the-breakout-or-wait-for-the-pullback (read 2026-12-05)
- Handa and Schwartz 1996: https://econpapers.repec.org/RePEc:bla:jfinan:v:51:y:1996:i:5:p:1835-61 (abstract summary)
- Hollifield, Miller and Sandås: https://repec.cepr.org/repec/cpr/ceprdp/Dp2843.pdf (not read)

## Measured 2026-12-05 (round 8): a buy stop above the signal bar's high
From [[2026-12-05 Strategies round 8, new sources and structure]], section 5, seven IDX trend strategies.
- **Rule:** instead of buying the next open, a buy stop one tick above the signal bar's high, live 2 sessions. No
  fill, no trade. About a quarter of the signals never fill.
- **Design (2018-2026):** the account's median return rose on 5 of 7 strategies; win rate +1.9 points and drawdown
  -2.3 points on average.
- **Held out (2015-2017, one look each on the four kept):** win rate up 6 to 11 points on all four (v8 36.7% to
  47.4%), expectancy up on all four, account return up on 3 (v8 +13.0% to +26.2%). Turtle After Sweep fails on the
  account: fewer trades.
- **Why it differs from waiting for a pullback or a hold** (both failed in round 7): it asks the price to keep going,
  and pays a higher price for the proof. The signals it drops are the breakouts that stall at once.
- **What did not work in the same test:** a failed-breakout exit (a close back under the signal bar's low within 10
  sessions) helps 2 of 7; breakout-day volume, high or low, carries no consistent information (0 of 7 and 2 of 7).
- **Limits:** one extra tick on every fill removes most of the design gain; gap fills (15-36% of fills) do worse than
  the rest on 5 of 7; real buy-on-break fills at an IDX broker are not measured.
- **In the DSL:** `entry: {stop: {within_bars: 2}}` (`docs/strategy-dsl.md`).
