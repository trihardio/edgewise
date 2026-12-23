# us_text: read the filings (2026-12-23)

**One survivor, small: Paper Sellers short.** 4.7% a year at 1x after costs and borrow, before interest on the cash, Sharpe 0.72, worst drawdown 9.5%, rolling 2015 to 2026. It is close to independent of every round 19 book. Everything that looked bigger was paid for by borrow fees we had set too low.

## What was built
- Every 8-K since 2009 with item codes and the second it was accepted (1.13M filings), 10-K and 10-Q structure and Loughran-McDonald word counts, 30 phrases from SEC full-text search, on round 19's survivor-free US price panel (dead companies included).
- `library.py`: 177 kinds of filing event, each judged against stocks of the same volatility, size and half-year return on the same day.
- `www.sec.gov` refuses a script that gives no contact, so raw filings were not read. Full-text search (`efts.sec.gov`) and `data.sec.gov` answer.

## The rule
1. Stocks of $300m or more, $3 or more, $2m a day or more, borrow fee under 3% a year.
2. Each January, keep the filing types that lost money for holders in earlier years: 63-session loss against matched stocks, after borrow and costs, over 2% on average with t over 2.5 (by week), at least 100 closed cases. The bar and the hold (7 bars, 42/63/84 sessions) are chosen each January by the book's own earlier Sharpe; since 2018 that has been 2%, 2.5, 63 sessions.
3. Short the stock at the next open. Size: 0.08% of capital a day of risk, at most 5% a name and 100% in all. A new filing extends the hold. Close after 63 sessions. Buy the same amount of IWM.
- In force for 2027: share sales without debt under a signed agreement (3.02 with 1.01, no 2.03), share sales with a deal, a board change or a press release (3.02 with 2.01, 5.02, 7.01), closed deals with board, bylaw or rights changes (2.01 with 5.02, 5.03, 3.03), change of control (5.01), form D, and a few pairs.

## Rolling result by year (1x, after costs)
| 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| -1 | 0 | 1 | 9 | 5 | 10 | -3 | 11 | 11 | 3 | 6 | 5 |

2015 and 2016 are the mean of all 21 settings (no history to choose from). Double costs and double borrow: 2.3% a year, Sharpe 0.38. Without the best year: 4.2%. One session late: 3.8% from 2017 against 6.5%. 1,891 trades, 1,349 companies, 1,363 entry days, 51% win against IWM, +1.3% of the position on average. No stop. At 2x: 9.2% a year, drawdown 19%, chance of losing half in five years about 0%.

## Luck checks
- **Random shorts** in matched stocks on the same days, 60 books: -4.2% a year, best -1.0%. The real book from 2017: +6.5%.
- **Treasury bills:** 1.9% a year.
- **SPY at the same volatility:** Sharpe over bills 0.68 against 0.72 for the book. A narrow win.
- On top of SPY: 18.2% a year against 13.1%, Sharpe 0.94 against 0.78, drawdown 30% against 34%. That needs portfolio margin.
- **Sameness:** highest correlation with a round 19 book 0.13 daily (Insider Scorecard), -0.16 weekly.

## What could break it
- Borrow comes from one day of IBKR's list (2026-12-23) fitted to stock facts and carried back to 2014. Today's 41 open names: real fee 1.2% on average, 1.1% charged, 3 names above 3%.
- The hold matters: 42 and 84 sessions give 3.9% and 3.5% where 63 gives 5.5%. The mean of all 21 settings is 2.2%.
- The shape of the book (fee ceiling, risk sizing, IWM hedge) was settled after seeing the whole sample. Only the types, the bar and the hold are chosen from the past.
- The ten best names make a third of the profit.
- About 1,450 versions were tried in this lab (`trials.csv`).

## Tier: WIN, a small one
It clears each test, two of them (SPY at equal volatility, double costs) without much room. Its use is as a second engine beside a long book.

## Live source
SEC full-text search gives each day's 8-Ks with item codes (tested today); `data.sec.gov` gives the acceptance time; IBKR's public shortable-stock file gives the real fee. The types are chosen again on 1 January.

## Dead, with the number
- Ranking tails (trees on forms, items, phrases, structure, tone, price): 4% to 27% a year at the first borrow model, -2% to 10% at the measured one, all 36 lose at double costs.
- 10-K and 10-Q change, length and tone: under 1% in 63 sessions between the ends.
- Drift after earnings releases at $300m+, from the next open: 0.0%. Raised guidance with a 3% to 8% jump: +1.2% in 63 sessions (t 1.9).
- Filing stories (one event after another, 3,999 kinds): 0.9% to 5.4%, no better than single events.
- Market-wide filing counts to time IWM or SPY: Sharpe 0.46 and 0.78 against 0.47 and 0.83 for holding.

## Faults found
- The first borrow model charged about a third of the real fee on hard-to-borrow stocks with these filings.
- The price panel misses some payouts (Elme Communities, 2026-01-08, -84%), which pays a short money it would never get, and has no dividends for dead names. Any round 19 short on this panel should be checked for it.
- Our own event measure counted a bought-out stock as 0% against a rising IWM for the full hold. Fixed.

## Files
`final.py` (rule and chain), `sim2.py` (book), `luck.py`, `live.py`, `library.py`, `returns_paper_sellers.csv`. Run order: `library.py`, `evgbm.py`, `allbooks.py`, `final.py`, `luck.py`, `live.py`.
