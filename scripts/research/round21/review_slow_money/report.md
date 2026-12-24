# Review of slow_money (round 21, 2026-12-24)

All three were rebuilt with new code (`lib.py`, `dollar.py`, `rupiah.py`, `btc.py`) from the lab's words, its raw files and the round 19 and 20 price files, before its code was opened.

| | Lab: a year / Sharpe / worst fall | Rebuilt | Verdict |
|---|---|---|---|
| Slow Dollar Account | 10.07% / 0.56 / 22.6% | 10.05% / 0.56 / 22.2% | HOLDS |
| Slow Rupiah Account | 12.55% / 0.64 / 25.9% | 12.86% / 0.65 / 22.3%; basket 3 points a year lower: 11.60% / 0.55 / 22.6% | WEAKER |
| Bitcoin Four-Year Cycle | 78.4% / 1.32 / 61.5% | 78.9% / 1.32 / 61.4%; with all price history: 45.5% / 0.89 / 86.2% | WEAKER |

## Slow Dollar Account
- Daily correlation with the lab's file 0.999. 2x costs 9.92%. Trading six sessions after the decision 10.0%.
- **A look into the future in the lab's code, harmless.** `eng.features` reads the value scores at the end of the month the decision falls in. Five of six slices decide 3 to 15 sessions into a new
  month, so they saw that month's closing yields early. My version has no such leak and makes the same. Fix it before it runs live.
- Gold from January 1999 to August 2000 is drawn between monthly prices, which shows it the next month's price. Holding each price until its month was over gives 10.27%, so nothing was gained by it. 1999 is the
  one year that differs by more than 2 points (17.6% lab, 13.6% or 23.2% mine).
- **What it is worth.** At equal swings since 1980: account 10.05%, S&P 500 and bills 8.9%, 60/40 9.9%, equal parts S&P, Nasdaq, gold and bonds 9.9%. The gain is the worst fall: 22% against 33% for equal parts.
  Since 2004 equal parts did better at equal swings (10.4% against 9.5%), and since 2015 clearly (11.3% against 8.5%). Those plain mixes are rebalanced daily without costs.
- 40 shifted dials (three slices, dial and size fixed): 15% made more, 5% had a better Sharpe, none fell less. The lab found 0% and 1% with 100 shifts.
- same.py on my rebuild: 0.81 daily and weekly with Leveraged Engine A. Same bet.

## Slow Rupiah Account
- Daily correlation 0.988 with my own baskets. 2x costs 13.2% (other sizes chosen in January, so not a real gain). Without 2025 11.1%.
- **The random-mix check used the wrong account.** The lab compared 1,000 random mixes with its month-end version (13.1%, Sharpe 0.71). The claimed account makes 12.55% with 0.64; the lab's own median random mix makes
  12.64% with 0.67. So the claim loses to a typical random mix of the same four assets. In my check 72% of 2,000 mixes did better (daily rebalancing, no costs, so flattering to them).
- **Dead names cannot enter the basket, after 2020 either.** The dividend file comes from today's Yahoo list. Of 968 stocks traded since 2020, 99 stopped trading before July 2026 and none of the 99 has a dividend on file.
  The lab's report says "dead names included"; for a basket chosen by dividends that is not so. The true loss is unknown. The lab's own 3 points a year, applied to every year, gives 11.60% / 0.55 / 22.6%.
- Deposit tax and US dividend tax on top moved the result by less than the January choice does (11.96%). Read all these as "about 12%".

## Bitcoin Four-Year Cycle
- With the lab's inputs the numbers match (correlation 0.999).
- **An undisclosed choice carries it.** The code starts bitcoin's past on 2011-06-01, days before that year's peak. The same price file starts in July 2010. The first window is learned from that past:

| Past starts | A year | Worst fall |
|---|---|---|
| July 2010 (all of it) | 45.5% | 86.2% |
| January 2011 | 53.7% | 85.0% |
| March 2011 | 63.6% | 76.2% |
| June 2011 (lab) | 78.9% | 61.4% |
| November 2012 (whole cycles only) | 83.4% | 60.3% |
| Holding | 49.9% | 83.8% |

  Whole cycles only is a fair rule too, but the lab did not say it had to choose, and with all the history the rule does worse than holding.
- By cycle, whole cycles only: 22x against 13x held, 20x against 7.6x, 1.3x against 0.7x. Three events. 7.4% of the 94 fixed windows beat it.
- 2x costs 83.3%, eight days late 76.5%, without 2017 51.6% (whole cycles only). The assumed date of the 2028 halving moves it between 80% and 85%.

## Not checked
The nine other countries, the choice among all 2,160 to 2,688 mixes, bitcoin as a tenth of the rupiah account, the daily-trend comparison, same.py for the rupiah and bitcoin files, the trial count, and the size of the
survivor effect in the dividend basket. Taxes in the dollar account are not charged.

## Files
`data/dollar.csv`, `data/rupiah.csv`, `data/btc.csv` (whole cycles only) are the rebuilds. `data/rupiah_basket3off.csv` and `data/btc_allhistory.csv` are the careful versions.
