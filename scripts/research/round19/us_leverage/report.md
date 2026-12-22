# US leveraged engine (round 19, 2026-12-22)

**Verdict: one WIN and one MOONSHOT.** Engine A made 27.2% a year in the rolling proof, 2004 to 2026, against 14.5% for QQQ and
17.8% for QQQ levered to the same volatility. Its worst drawdown was 42%, against 73% for the levered QQQ. Engine B adds a bitcoin
trend sleeve and made 39.6% a year since 2018, but bitcoin was chosen with hindsight and the sample is nine years.

## What Engine A does
- **Rotation (half the risk).** Holds whichever of TQQQ, SOXL, UPRO, TMF (bonds) and UGL (gold) have beaten T-bills over 1 to 12
  months. Checked weekly. It is the average of 36 versions, so no single lookback was picked. Nothing rising means T-bills.
- **Dip overlay (half the risk).** When QQQ, SMH or SPY closes in the bottom of its day's range, buy the 3x fund at the next open and
  sell when the signal is gone, usually within days.
- **Live size.** Exposure times 3, volatility capped at 60%, never more than 100% of the account, no margin loan.
- **Fills.** Signal at the close, trade at the next open, 0.05% a side. Fund returns are the real ones after launch. Before launch they
  are 2x or 3x the index minus T-bill financing and a yearly drag fitted to the real funds (1.9% to 6%).
- `engine.py` is the standalone rule. It matches the research code to 1e-15.

## Rolling proof
Each January the procedure picks mix and size among 40 versions from earlier years only: highest past growth with past drawdown within 50%.
It picked rotation alone until 2008 and both parts (size 3) every year since.

| Year | A | QQQ | B | | Year | A | QQQ | B |
|---|---|---|---|---|---|---|---|---|
| 2004 | -12.4 | 10.5 | | | 2016 | 18.4 | 7.1 | |
| 2005 | -0.8 | 1.6 | | | 2017 | 79.7 | 32.7 | |
| 2006 | 9.8 | 7.1 | | | 2018 | -13.5 | -0.1 | -26.9 |
| 2007 | 24.5 | 19.0 | | | 2019 | 38.0 | 39.0 | 58.9 |
| 2008 | 36.1 | -41.7 | | | 2020 | 84.0 | 48.4 | 120.1 |
| 2009 | 37.6 | 54.7 | | | 2021 | 40.4 | 27.4 | 79.3 |
| 2010 | 37.0 | 20.1 | | | 2022 | -11.1 | -32.6 | -25.4 |
| 2011 | 18.7 | 3.5 | | | 2023 | 56.3 | 54.9 | 72.7 |
| 2012 | 3.8 | 18.1 | | | 2024 | 22.9 | 25.6 | 45.1 |
| 2013 | 91.7 | 36.6 | | | 2025 | 106.0 | 20.8 | 77.9 |
| 2014 | 30.1 | 19.2 | | | 2026 to 21 Dec | 16.1 | 10.9 | 29.7 |
| 2015 | -0.2 | 9.4 | | | | | | |

| | Return a year | Sharpe | Max drawdown | Volatility |
|---|---|---|---|---|
| **A, rolling, 2004-26** | **27.2%** | 0.83 | 42.3% | 34.1% |
| A at 2x costs (picks rerun) | 20.6% | 0.65 | 53.7% | 36.1% |
| A filled at the next close instead of the open | 21.7% | 0.70 | 41.9% | 34.2% |
| A without its best year (2025) | 24.5% | 0.77 | | |
| A, same weights in 1x funds | 11.5% | 0.79 | 20.3% | 12.6% |
| QQQ held at 1.58x (same volatility) | 17.8% | 0.60 | 73.2% | 34.1% |
| QQQ | 14.5% | 0.65 | 53.4% | 21.6% |
| **B, rolling, 2018-26** | **39.6%** | 1.07 | 40.3% | 34.1% |
| B at 2x costs / without 2020 | 36.6% / 31.8% | 1.01 / 0.90 | 41.5% / | |
| B, same weights in 1x funds | 21.9% | 1.03 | 30.6% | 18.2% |
| A over B's years | 32.7% | 0.88 | 35.1% | 37.1% |

December 2026 to the 21st: A +2.7%, B +3.9%, QQQ +3.2%.
Other January rules gave 16.3% (drawdown within 30%), 20.1% (best Sharpe), 20.6% (within 40%) and 31.6% (no limit). The choice of rule
matters; read A as "20% to 30% a year". I looked at all five results.

## Luck checks
- **Dips on random dates,** same size and rotation, 200 runs on the size-4 version: Sharpe 0.49 to 0.75 (5th to 95th percentile), engine 0.94. No run matched it.
- **Whole book moved in time:** A is beaten by 6% of 120 shifts on return and 4% on Sharpe. B by 3% and 2% of 200.
- **Return beyond simply holding the five assets:** 8.3% a year, t 1.7. Good, not proven. 2004-12: -1.9%. Since 2013: +8.9%, t 1.7.
- **Sharpe above QQQ** in 84% of resampled histories.
- **Without the tech funds** (UPRO, TMF, UGL only, size 4): 27.1%, Sharpe 0.89. Non-tech sectors: 24.0%, 0.82. Small caps, Dow and foreign added
  to SPY: 20.3%, 0.68. In all eight fund lists the two parts together beat either alone.

## What could break it
- **It will hurt.** Chance of a 50% fall from a peak in ten years: 37% for A, 30% for B (resampled days). A spent 579 trading days in a row below a peak.
  Worst day -12.6% (A), -15.0% (B). The live version also fell 48% in 1997-2003.
- **The dip effect lives in US tech.** After 2013 it is strong in QQQ, XLK and SMH (22 to 31 bp a day held, against 5 to 7 on other days) and absent
  in most foreign indexes and defensive sectors. Buying two-day dips (RSI) on the Nasdaq lost money before 2000.
- **It must trade at the US open.** One more day of delay takes the size-4 version from 34.7% to 21.4%. About 44x the account trades each year.
- **B rests on bitcoin.** Fund cost is modelled at 0.25% a year. Before 2024 there was no US spot fund.
- Taxes are not included.
- The two families were chosen after seeing the whole history. The rolling proof covers mix and size only.

## Today (close of 21 December)
All five assets are below their own momentum, so A is about 90% T-bills with 7% TQQQ and 3% SOXL.

## Dead
Short volatility, long volatility, overnight-only as a separate book (not run: 0.1% a round trip each day costs about 25% a year), turn of month
after 2012, single-index trend on 3x funds, the ridge model on NDX and SPX, fitted Kelly stack.

## Counting and data
597 lines in `trials.csv`, plus about 260 on/off cells read in `sig.py` and `s4.py`, which are not in that file. Yahoo through yfinance, FRED, Ken French, Cboe VIX
futures. LBMA gold refused the script, so gold starts in 2000. Scrambling all prices after a date left earlier weights unchanged. A
share-by-share account on real fund prices since 2010 gave 37.3% a year against 37.7% in the engine (size 4). Opens at 09:30 from LSE Data
matched Yahoo within 0.1% on average in the four windows checked (21 to 34 days each).
Run order: `data.py`, `panel.py`, `vixfut.py`, `ens.py`, `final.py luck`, `extra.py`, `engine.py`.
