# Round 19, us_factory: report (2026-12-22)

## Verdict
**Two real effects, neither a clean win.** (1) Hot IPOs fall in the 15 sessions before their 180-day lock-up ends. (2) Stocks bought by several insiders rise for about
five sessions after the filing, but mostly in small stocks where the spread takes half or more of it. Both are **MOONSHOT**: small paper accounts, mainly to measure borrow fees and fills.

| Rolling proof, 1x, after costs | A year | Sharpe | Drawdown | 2x costs | Without best year | SPY at the same volatility |
|---|---|---|---|---|---|---|
| **Lock-up Fade**, 2014 to 2026-12-21 | **11.7%** | 0.91 | 20% | 10.9% | 8.2% | 10.0% (0.80) |
| **Insider Scorecard**, 2013 on, each stock's measured spread | **8.5%** | 0.55 | 44% | **-8.3%** | 5.4% | about SPY's 14.4%, Sharpe 0.88 |
| Insider Scorecard with my assumed costs (0.25% a side on average) | 18.6% | 1.04 | 44% | 9.6% | 15.5% | 15.2% (0.88) |

| Year % | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Lock-up Fade | | 5 | -8 | 9 | 10 | 15 | 34 | 38 | 62 | 3 | 0 | -3 | 0 | 5 |
| Scorecard, measured spread | 15 | 17 | -7 | 10 | 11 | -15 | 57 | 11 | 20 | -3 | 29 | 3 | 13 | -21 |

## Data, and how dead companies are handled
- www.sec.gov refuses undeclared scripts, so I used public copies on Hugging Face: Form 4 with acceptance times (2006 to 2026-12-22), all EDGAR filings by form and date (to 2026-12-01), cover-page share counts.
- **Survivor-free price panel** (`panel.py`): 12,842 issuers, 2010 to 2026-12-21. SEC fails-to-deliver files print a closing price for almost every stock, dead or alive.
  I followed each issuer by CIK and CUSIP through ticker changes, reverse splits and the move to OTC. Yahoo replaces it (opens, volume, dividends) where the two agree day by day.
  In 2012, 45% of the stocks over $3 have no Yahoo series today: a Yahoo-only test would miss them.
- A last print with no sign of a deal books -50% the next day (-100% changes nothing: 18.5%). Dead names have no opens, so they are bought at the close, which is worse.
- Gaps: no volume and thinner prints for dead names, their dividends are missing, forward splits are inferred, 6% of insider filings have no price series.

## Lock-up Fade, the rule
- **IPO:** first 424B4, 10 to 600 days after the first S-1/F-1/S-11, first price within 6 sessions. Daily volatility over 0.8% (drops blank-check shells). Price $5+.
- **Short** at the close 10, 15 or 20 sessions before day 180 (calendar days from the 424B4). **Cover** at the close 1 session before, on, or 3 sessions after it. Long IWM for the same amount.
- **Which:** cap $1bn+, or up 30%+ since the first close, or both, either, all; turnover $2m+ or $10m+ a day. 90 versions. Each January the best five by Sharpe on earlier years trade the next year.
- 25% of equity a trade, at most four. Costs 0.13% to 0.25% a side with the hedge, borrow 25% a year.
- **Luck check:** the same rules around a false expiry 60 or 45 sessions early, or 30, 50, 70 late: -0.6%, 1.7%, -7.6%, -14.2%, -13.6% a year. One session late: 11.3%.
- **What could break it:** borrow is a guess (50% a year: 7.7%; 100%: 0.2%). **2022 to 2026 made 0.9% a year, under cash.** Without 2020 and 2021: 5.9%.
  I saw the "up 30%" filter on the full history before building the grid; without it the chain makes 3.8%. Early lock-up releases are not modelled.
- Next expiries in the data: DPC 12-23, SIND 12-26, CSQR and STDN 2027-01-12. None is up since its IPO, so the versions in use now would take none. They have found about 1 to 10 trades a year since 2023.

## Insider Scorecard, the rule
- **Event:** open-market purchases (Form 4 code P, original filings, price within 7% of the market's range), $50,000+ in 21 sessions, price $2+, cap under $5bn, turnover $200,000+.
- **Score:** ridge regression on 28 facts known that evening (`ridge2.py`), fitted each January on closed earlier trades. Strongest: officers and directors buying times share of the company bought, CEO or CFO in it,
  size against their holding, first buy in a year; an offering prospectus counts against.
- **Buy** the top 5% and 10% at the next open, hold 3, 5 or 10 sessions, 5 or 10 slots. The book is the plain average of all 12 settings, so none was picked.
- **Luck check:** random insider buys in the same number: 1% to 4% a year (assumed costs), -5% to -8% (measured spread). Same stocks 40 to 120 sessions later: 0.0% over IWM.
- A fixed rule (3+ insiders, 0.1%+ of the company, someone new) gained 2.1% over IWM in five sessions before costs, positive in all 15 years (1,631 trades).
- **What could break it:** the spread. Gross gain 1.3% in five sessions against 1.0% measured for the round trip (this estimator reads high on liquid stocks, so the truth is between the two rows). Bought at the close instead of the open: 0.4% a year.
  Caps over $300m only: 3.6% with the assumed costs. At 2x leverage: 29.5% a year with a 71% drawdown and a 24% chance of a 50% fall in three years (assumed costs).
- Idle money in SPY: 18.1% a year with the measured spread, the same as SPY at that volatility (18.4%).

## Together
Correlation 0.02. SPY held at 1x plus the Lock-up Fade on margin: 26.3% a year against 13.1% for SPY, Sharpe 1.19 against 0.80, drawdown 35%. This uses more than 1x, and most of the gain is 2019 to 2021.

## Dead, with numbers
- **Shorting diluters** (S-1, 424B3, EFFECT filers): they trail IWM by 7% to 19% in six months, yet 54 books made -6.2% to 3.6% a year after borrow, costs and squeezes.
- **Spin-offs:** 193, +7.5% in a year (t 1.8), negative in 2010 to 2014. **Momentum** top tenth +2.2% a year (t 0.7), **52-week high** +1.9%.
- **Weekly reversal:** losers +5.3% a year over IWM before costs at 100% weekly turnover: costs take it. **Insider rule grid** (576): chain 9% to 12%, about 0 at 2x costs.
- **Insider breadth as a market timer:** SPY +2.1% in the 21 days after the highest readings, +1.0% after the lowest. A lean, not a system. 128 filing types: no tradable long.
- Not repeated: earnings drift, gap drift (dead in `rescue_stocks`). Not tested: index changes, biotech.

## Mistakes caught on the way
A feature that told the model which stocks survived (flattered some settings by up to 13 points a year), stale prints booked as fills, open fills paid with that day's closing sales. All fixed before the numbers above.

## Run
`get_hf.py`, `get_cat.py`, `ins_ev.py`, `conv.py`, `panel.py`, `split.py`, `ev.py`, `feat.py`, `spread.py`, `short.py`, `lock.py`, `lockbook.py`, `lockroll.py`, `ridge2.py`, `final.py`, `final2.py`, `overlay.py`, `check.py` (asserts). The two files in `data/facts/` come from DenyTranDFW/edgar_xbrl_companyfacts. 1,891 versions in `trials.csv`.
