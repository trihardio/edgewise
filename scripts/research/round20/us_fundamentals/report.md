# Round 20, us_fundamentals: report (2026-12-23)

## Verdict
**One real find: Filing Drift, tier WIN.** In the month after a small US company files its 10-Q or 10-K, the best-looking accounts keep rising. A model that reads only the numbers as first filed picks about
one filing in a hundred; buy at the next close, sell 21 sessions later. Everything slower (monthly or quarterly factor books, long, short or both) has no edge over SPY.

| Rolling choice 2016-01-01 to 2026-12-21, after costs | A year | Sharpe | Worst fall | Without best year |
|---|---|---|---|---|
| **Filing Drift**, idle money in T-bills (invested 32% of the time) | **22.8%** | 1.54 | 28% | 20% |
| the same at 2x costs | 14.1% | 0.95 | 45% | 11% |
| the same bought one day later | 17.1% | 1.22 | 32% | 15% |
| the same, the score itself also chosen by history (486 versions) | 18.4% | 1.35 | 21% | |
| Filing Drift, idle money in SPY only when sales breadth is good (`timer.py`) | 28.5% | 1.61 | 27% | 26% |
| Filing Drift, idle money always in SPY | 28.7% | 1.27 | 38% | 25% |
| SPY / SPY held to the same volatility / T-bills | 14.2% / 11.8% / 2.3% | 0.83 / 0.87 | 34% / 27% | |

| Year % | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Filing Drift | 35 | 21 | -10 | 21 | 43 | -2 | 17 | 31 | 23 | 48 | 35 |
| idle money in the switch | 35 | 36 | -11 | 25 | 44 | 12 | 18 | 35 | 35 | 57 | 40 |
| SPY | 12 | 22 | -5 | 31 | 18 | 29 | -18 | 26 | 25 | 18 | 8 |

## The rule
1. **Data:** every first 10-Q or 10-K of a period, values as first filed, known on the evening of the filing day (`facts.py`, `evt.py`, `evt2.py`: 98 facts: accounts, accounts over market value, price state, 8-K timing, insider buying).
2. **Score:** each January fit on all filings whose window has closed: trees (`gbm.c`, 3 seeds) and a ridge, on all facts and on accounts only, for the 10, 21 and 42-session return over IWM: 12 models. Each model's score becomes its rank among
   the filings of the last 250 sessions; average the 12, rank again. That is `grand` (0 to 1).
3. **Trade:** market value $50m to $300m, price $2+, spread under 1.5% a side. If `grand` is over the cut, buy at the close of the next session, 1/n of equity, best scores first, never more than n names. Sell at the close H sessions later. No stop (a 15% stop changes little).
4. **Versions:** 3 size bands x cut 0.97, 0.98, 0.99 x H 10, 21, 42 x n 10, 20 = 54. Each January run the best five by Sharpe since 2014 side by side for the next year. 55 choices so far: 54 times $50-300m, 48 times H 21. For 2027: 0.99 n 10, 0.99 n 20, 0.98 n 20, 0.98 n 10, 0.97 n 20, all $50-300m, H 21.
   Simple form: cut 0.98, H 21, n 20: 20.5% a year, Sharpe 1.60, worst fall 20%, 829 trades, 57% winners, average trade +4.9%.
- **Costs:** measured half-spread, at least the median of the size group (median 0.6% a side), plus 0.05% commission a side.

## Luck checks
- 150 random pickers with the same band, cut, slots and costs: 1.8% a year on average, best 9.9%. Ours 20.5%.
- The same names bought 1, 2, 5 and 21 sessions later (first model, fixed form): 21, 19, 11 and 5% a year against 27%. The edge sits in the first weeks after the filing.
- The same models on price, size and 8-K timing only: 6 to 7% a year. On accounts only: 19%. The accounts carry it.
- 54 of 54 versions, and 486 of 486 in the wide grid, made money. 37 of 43 calendar quarters were up (t 3.9 over quarters). Names without a Yahoo series today (mostly dead) earned 6.6% a trade, the others 7.8% (first model).
- **Fresh season, 1 October to 14 December 2026** (the data source ends on 30 September; I read the filings from data.sec.gov): the ranking held (worst fifth -7.9% v IWM, best fifth -0.3%, n 375), but small caps as a group lost 4% to IWM.
  18 closed picks made -0.8% v IWM, one of them -64%. The simple book lost 4.0% while IWM lost 3.3%. A losing quarter, not a proof either way.

## Sameness
Closest round 19 book: Insider Scorecard, 0.52 weekly. Different bet. The version with idle money always in SPY reaches 0.72 with Discount Snapback, through SPY.

## What could break it
- **Spreads.** Costs three times as high leave 9.7% a year. Only stocks trading $1m+ a day: 12.5%. $5+ stocks only: 18.2%. Real fills in $50-300m stocks are the first thing paper trading must measure.
- **A few big winners pay:** without the best 25 of 493 trades (first model) the summed profit falls by more than half. Skipping trades is costly.
- I saw full-history results of the first model (cut 1%, 21 sessions, $50-300m) before I built the grid, so the band and the window are not blind choices. 1,101 versions logged in `trials.csv`.
- It falls with small caps (correlation with IWM 0.53). Losing years: 2018, 2021.
- About 18% of picks have no Yahoo series today; their prices come from SEC fails-to-deliver files.

## Live feed (works, free)
Who filed: `efts.sec.gov` search by form and date. Numbers: `data.sec.gov` company facts, one request a company (about 130 KB), read with the source's own tag list (`live_facts.py`, `live_join.py`): 95 to 100% equal to the source;
with the source hidden after 30 June 2026 and the July to September filings read live, 20 of the backtest's 21 picks over 0.98 came out again, score correlation 0.996 (`parity2.py`). Prices: Yahoo. Models are saved: `data/model_2026.pkl`, `data/model_2027.pkl` (use from 1 January 2027). Busy weeks: late February to March, early May, early August, early November.

## Dead
- Ranking all stocks monthly or quarterly on 99 facts (ridge, trees, 5 size bands): 9 to 14.5% a year, no alpha over SPY. 12 classic mixes (buyback and cash flow, profit and value, surprise and momentum, low accruals...): rolling 10 to 14% v SPY 14%.
- Shorting the worst accounts: as a monthly basket t 1.8 at best and 2026 pays most of it; after filings, with the calibrated borrow fee, 0.2% a year.
- Filings at $300m-2bn: about half to two thirds of the edge a trade and a weaker book (first model 14% v 27% a year); above $2bn nothing after costs.
- Breadth of accelerating sales as a switch for SPY: 9.8% a year, Sharpe 1.10, worst fall 12% (rolling choice of 16), but only about seven spells out of the market. Useful for idle money, too thin alone.
