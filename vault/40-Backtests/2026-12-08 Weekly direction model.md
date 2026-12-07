---
type: backtest
strategy: "Weekly direction model (brief/week.py)"
symbols: [SP:SPX, NASDAQ:NDX, TVC:RUT, TVC:SX5E, TVC:NI225, TVC:HSI, IDX:COMPOSITE, AMEX:EEM, TVC:US10Y, TVC:DXY, FX:EURUSD, FX:USDJPY, FX:USDIDR, COMEX:GC1!, COMEX:SI1!, COMEX:HG1!, NYMEX:CL1!, BINANCE:BTCUSDT, BINANCE:ETHUSDT]
timeframe: 1w
period: 2004-01-02 → 2026-12-04 (forecasts from 2009 for markets with full history; Bitcoin from 2021, Ethereum from 2024)
engine: walk-forward logistic regression + shuffle test
verdict: fail
tags: [backtest, weekly, direction, prediction, cross-asset, world-week]
source: claude
updated: 2026-12-08
---
# 2026-12-08 Weekly direction model

**Verdict: next week's direction is not predictable from this week's cross-market data for 17 of 19 markets. One
specification, no tuning, every out-of-sample forecast counted: hit rates run 50.0% to 55.9%, and only
6 of 19 beat "always say the commoner side". Two pass the shuffle test at 5% (Hang Seng,
USD/JPY); with 19 markets about one passes by chance, and neither beats its base rate by more than 2 points. The 80%
range is the part that works: it held 78.3% to 80.8% of weeks in every market.** Asked by Rassam on
2026-12-08: "a very accurate prediction of market direction for the next week" from "multiple confluences from multiple
markets and sectors". The page prints this record beside every lean.

Reproduce: `.venv/bin/python -m edgewise week --update` (the saved report in `data/briefs/week/` carries every figure below).
Code: `src/edgewise/brief/week.py`. Screen: Brief → World week. Method note: [[World Week Report]]. Decision: D-176.

## Method
- **Week:** Friday close to Friday close for every market, crypto included. Yahoo daily closes; commodity prices are
  front-month futures, which jump at each contract roll.
- **Model:** per market, a ridge-penalised logistic regression (penalty 0.1 on standardised weights, the value
  `brief/predict.py` uses; not tuned here) on 18 features known at the Friday close: the market's own 1, 4, 13 and
  52-week change, its distance from its 40-week average, its 13-week over 52-week volatility; the S&P 500's 1 and
  4-week return; the VIX level, its 1-week change and its ratio to the 3-month VIX; the US 10-year yield's 4-week
  change; the 5s30s slope; 4-week returns of the dollar index, high-yield credit, oil and gold; copper against gold
  over 13 weeks.
- **Walk-forward:** first forecast after 312 weeks of history, refit every 52 weeks on everything before, the newest
  finished week left out. The feature list was fixed before any result was read; nothing was selected on the test.
- **Scoring:** hit = the lean (chance above or below 50%) matched the sign of the next week's move. Base = the share of
  the commoner side. p = share of 2,000 shuffles of the calls against the outcomes that hit at least as often.
  "Edge" needs hit above base and p below 0.05.
- **Range:** this week's EWMA volatility (decay 0.94) times the 10th and 90th percentile of the 260 standardised
  weekly moves before it.

## Direction, out of sample
| Market | Weeks | From | Hit | Up weeks | Base | p (shuffle) | Edge | Hit since 2020 (weeks) | Hit when the lean is 55% or surer (weeks) | 80% range held |
|---|---|---|---|---|---|---|---|---|---|---|
| S&P 500 | 884 | 2009 | 55.7% | 58.0% | 58.0% | 0.899 | no | 54.8% (361) | 57.1% (522) | 79.3% |
| Nasdaq 100 | 884 | 2009 | 55.9% | 58.0% | 58.0% | 0.968 | no | 56.0% (361) | 54.8% (480) | 79.2% |
| Russell 2000 | 884 | 2009 | 55.4% | 56.0% | 56.0% | 0.123 | no | 52.1% (361) | 56.3% (458) | 79.9% |
| Euro Stoxx 50 | 663 | 2014 | 55.7% | 56.0% | 56.0% | 0.254 | no | 57.6% (361) | 56.9% (325) | 79.0% |
| Nikkei 225 (Japan) | 881 | 2009 | 55.4% | 55.8% | 55.8% | 0.140 | no | 55.6% (360) | 58.9% (562) | 78.9% |
| Hang Seng (Hong Kong) | 884 | 2009 | 54.5% | 52.7% | 52.7% | 0.018 | yes | 52.6% (361) | 53.9% (544) | 79.0% |
| IHSG (Indonesia) | 849 | 2010 | 55.7% | 56.5% | 56.5% | 0.781 | no | 53.6% (351) | 56.8% (759) | 79.4% |
| Emerging-market stocks (EEM) | 862 | 2010 | 53.4% | 53.7% | 53.7% | 0.192 | no | 54.6% (357) | 54.6% (416) | 78.3% |
| US 10-year yield | 880 | 2009 | 52.0% | 48.6% | 51.4% | 0.129 | no | 49.2% (360) | 51.8% (448) | 80.8% |
| Dollar index | 880 | 2009 | 50.0% | 52.8% | 52.8% | 0.457 | no | 49.7% (360) | 52.8% (305) | 79.9% |
| EUR/USD | 832 | 2010 | 51.3% | 48.6% | 51.4% | 0.261 | no | 52.6% (361) | 50.2% (201) | 79.9% |
| USD/JPY | 880 | 2010 | 54.1% | 53.2% | 53.2% | 0.007 | yes | 55.4% (361) | 56.6% (380) | 79.3% |
| USD/IDR | 767 | 2012 | 54.1% | 56.8% | 56.8% | 0.249 | no | 52.6% (361) | 56.1% (387) | 79.1% |
| Gold | 884 | 2009 | 55.2% | 55.1% | 55.1% | 0.287 | no | 58.2% (361) | 55.2% (736) | 78.8% |
| Silver | 884 | 2009 | 51.1% | 51.7% | 51.7% | 0.668 | no | 54.3% (361) | 51.5% (585) | 79.3% |
| Copper | 882 | 2009 | 50.8% | 50.8% | 50.8% | 0.453 | no | 54.8% (361) | 48.8% (301) | 80.2% |
| WTI crude | 884 | 2009 | 53.2% | 52.7% | 52.7% | 0.191 | no | 55.4% (361) | 54.3% (492) | 80.2% |
| Bitcoin | 273 | 2021 | 53.1% | 48.7% | 51.3% | 0.158 | no | 53.1% (273) | 54.3% (173) | 79.1% |
| Ethereum | 109 | 2024 | 51.4% | 47.7% | 52.3% | 0.337 | no | 51.4% (109) | 52.7% (55) | 78.9% |

Last 12 finished weeks (11 Sep to 27 Nov 2026), all markets: 47% of 228 leans were right.

## What the cross-market signals of this week did before
A signal = both legs moved at least half their usual weekly size (the standard deviation of the 156 weeks before).
Next-week move of the subject after every earlier week with the same pairing, against all weeks.

| Signal (week of 4 Dec 2026) | Subject | Weeks like it | Mean next week | All weeks | Up | All weeks up | t |
|---|---|---|---|---|---|---|---|
| Gold rose against higher yields | Gold | 89 | +0.32 | +0.22 | 65% | 57% | +0.4 |
| Bear flattener: yields rose, short end fastest | S&P 500 | 114 | -0.02 | +0.19 | 58% | 57% | -1.0 |
| Emerging markets rose against a stronger dollar | IHSG (Indonesia) | 64 | -0.12 | +0.23 | 55% | 58% | -1.2 |

None differs from an ordinary week (|t| below 2). The readings describe the week; they are not forecasts.

## Risk-gauge score and the S&P 500's next week
Nine gauges vote risk-on, risk-off or neutral (S&P 500, small against large caps, discretionary against staples,
high-yield credit, emerging-market stocks, copper against gold, Bitcoin, the VIX, the dollar).

| Score | Weeks | Mean next week | Up | t against all weeks |
|---|---|---|---|---|
| −4 or lower | 210 | +0.33% | 59% | +0.5 |
| −3 to −2 | 181 | +0.09% | 55% | -0.6 |
| −1 to +1 | 359 | +0.20% | 58% | +0.1 |
| +2 to +3 | 212 | +0.19% | 53% | +0.0 |
| +4 or higher | 241 | +0.13% | 59% | -0.5 |

No bucket differs from the rest: a risk-off week is not followed by a worse week, nor a risk-on week by a better one.

## Limits
- USD/IDR and USD/CNY come from the European Central Bank's daily reference rates (14:15 Frankfurt, from April 2005),
  not Yahoo. Yahoo's USD/IDR carries bad ticks (17,708 on 27 Nov 2026 between 18,243 and 18,350; 28 spike-and-back
  days in its history against 12 in the ECB series), and the first run of this test used it: the USD/IDR row then read
  54.7% of 841 weeks, p 0.075. The row above is the rerun on ECB rates, same specification. Found by the World Desk's
  rates and currencies specialist against Reuters/LSEG and Bank Indonesia reports.
- Brent and WTI are front-month series. In the week of 30 Nov 2026 Brent changed contract (January to February): on
  1 Dec WTI rose 4.9% while the Brent series fell 0.9%. The report flags any week the two crudes part by 3 points or
  more (about one week in ten).
- Yahoo's FX and index bars carry no clock time; the Friday bar is taken as the Friday close. Asian and European
  Friday closes precede New York's, so no feature is from the future.
- One more look at the IHSG's 2020-2026 weeks, after D-072's. The specification is the same for all 19 markets and
  was not adjusted to it; the result agrees with D-072 (nothing known at the close calls the IHSG's week).
- 19 markets were tested at once: the two "edges" are what chance alone would produce. Neither feeds a strategy,
  a grade or a bot decision.
- Ethereum has 109 scored weeks and Bitcoin 273: too few to rule an edge in or out.
- Costs are not in a hit rate. A 55% hit rate with symmetric moves does not cover a futures round trip every week.
