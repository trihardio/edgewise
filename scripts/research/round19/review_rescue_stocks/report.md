# Review of rescue_stocks (2026-12-22)

Both books were rebuilt from the written rules before the lab's code was opened: own panel, own simulator in C, own January choice.
The entry days of the 11 rules in the Rescue Book come from the app's own engine, run again on my panel; I did not rewrite those rules.

| Chain 2008 to 2026, 1x, after costs | A year | Sharpe | Drawdown | Without best year | 2x costs | Verdict |
|---|---|---|---|---|---|---|
| Trend State Book, lab | 21.3% | 1.40 | 27% | 18.3% | 17.2% | |
| Rebuilt, same Yahoo list | 23.3% | 1.33 | 28% | 20.3% | 17.2% | |
| **Rebuilt, exchange files from 2020, dead names in** | **19.4%** | **1.21** | **23%** | 17.1% | 14 to 15% | **HOLDS, about 2 points lower** |
| Rescue Book, lab | 23.6% | 1.41 | 29% | 19.2% | 18.9% | |
| **Rebuilt, exchange files from 2020, dead names in** | **22.3%** | **1.27** | **31%** | 18.0% | 16.4% | **HOLDS as a MOONSHOT** |

Trend by year (corrected): 08 -4, 09 14, 10 48, 11 11, 12 27, 13 18, 14 -2, 15 -6, 16 32, 17 18, 18 22, 19 9, 20 21, 21 65, 22 30, 23 12, 24 22, 25 61, 26 -14.
Rescue by year (corrected): 08 3, 09 22, 10 70, 11 11, 12 46, 13 -2, 14 13, 15 -6, 16 27, 17 18, 18 32, 19 5, 20 18, 21 125, 22 23, 23 5, 24 9, 25 76, 26 -20.

## Checks
- **Future data: none found.** Trend candidates and ranks rebuilt from cut data match at three dates. Rule signals on 60 stocks match at two cuts (0 of 2,807 differ).
- **Fills:** limit opens and lock days are handled. The lab does not test for zero volume on the fill day; barring such fills changed nothing.
  Fills at the next close instead of the next open: Trend 16.0%. One session late (first simulator version): Trend 17.7%; Rescue 24.1%.
- **Dead names:** including them from 2020 costs the Trend Book about 3 points (medians 22.9% against 19.8%). Before 2020 no source here has them, so 2008-19 is still flattered.
- **Luck:** random order inside the same trend state makes 15.1% (5 to 95%: 11.4 to 19.7). The ranked book with the same missed signals makes 19.8% (18.3 to 21.4). The ranking adds about 5 points, as claimed.
- **Thresholds:** 252-session gain of 0, 10, 50 or 100%, breadth off, 40 or 60%, and price floors of Rp 100 or 200 give 15.0 to 21.7%. The result does not hang on one setting.
- **Market exposure:** beta 0.17 to IHSG and 0.17 to equal-weight stocks; about 16% a year is left (t 5.0). Sharpe net of 5.7% cash is 0.85.
- **January switches** are free in the lab's chain. Charging 2.2% per replaced version costs 0.5 points.
- **Few names:** without its ten best stocks the Trend Book makes 14.4%, the Rescue Book 14.9%.
- **Size is the real limit.** With impact of 10% x square root of the share of a day's value, and at most 10% of a day: Rp 100m account 16.8%, Rp 500m 12.8%, Rp 2bn 8.1%. That impact size is my assumption.
  Rp 5 bn a day floor: Trend 13.7% (first simulator version), Rescue 16.5%.

## Gaps against the lab
- Daily correlation with the lab's files is about 0.86 for both books. The differences: market = IHSG here and equal-weight there; simple and Wilder ATR; 22-day high of highs and of closes.
- **Rescue Book on exchange files, 2023-26:** the lab got 6.0%. With its own January picks and start date I get 16.7% (8.6 to 18.8 when a fifth of signals is missed).
  I first suspected its short price history (rules warmed up only from 2021-11), but its own signals in my simulator do no worse, so that is not it. The cause is not found; slot luck is the likely one.
  The lab's low figure is inside the bad tail, not proof of failure. Still, 2023-26 without 2025 is about zero (-0.2%).
- Trend Book on exchange files, 2023-26: lab 22.9%, mine 24.1% with its picks; without 2025 7.8%.
- **The stop is touchy.** My first version set the stop 3 ATR under the price paid, ticks included, instead of under the open. The chain hardly moved at 1x (19.1%), but 2x costs fell to 8.1% and drawdown there to 54%.

## Not checked
Stocks delisted before 2020; whether the trend-state idea was picked by earlier rounds after seeing these years (the lab says it was); real fills in thin stocks; the US "dead" claims.

## Files
`panel.py`, `sim.c`, `book.py`, `t1.py`, `stress.py`, `jitter.py`, `robust.py`, `signals.py`, `rescue.py`, `rescue2.py`, `gap.py`. Build the simulator with `clang -O3 -shared -fPIC -o data/sim.so sim.c`.
Corrected daily returns: `returns_trend_splice.csv`, `returns_rescue_splice.csv` (`returns_trend_yh.csv` is the Yahoo-only rebuild).
