# Review of the macro lab, round 19 (2026-12-22)

**Both claims hold as stated.** I rebuilt them with my own code from the raw contract files before reading the lab's code. The numbers match
and I found no future data that matters. The return is still mostly old: since 2016 the trend-carry book is no better than holding every
market long, and its alpha is not significant. Judge it on 3-5% a year above cash at 10% volatility, not 11%.

| Above T-bills, after costs, 2000-2026 | Lab | My rebuild |
|---|---|---|
| Trend-carry, 10% vol: a year / Sharpe / drawdown | 11.0% / 1.09 / 23.8% | 10.8% / 1.06 / 22.6% |
| Trend-carry, 1x gross | 1.9% / 0.84 / 10.6% | 1.6% / 0.86 / 8.7% |
| Trend-carry Sharpe at 2x costs / 2016-26 / Apr 2024 on | 0.89 / 0.49 / -0.02 | 0.79 / 0.39 / -0.10 |
| Macro mix, 10% vol | 10.7% / 1.05 / 18.0% | 10.9% / 1.07 / 20.9% |
| Macro mix divided by 7.6 | 1.4% / 1.05 / 2.5% | 1.4% / 1.07 / 3.0% |
| Macro mix Sharpe at 2x costs / 2016-26 / Apr 2024 on | 0.65 / 0.84 / 0.58 | 0.62 / 0.73 / 0.67 |

Daily correlation with the lab: 0.96 for the book, 0.91 for the mix.

## Trend-carry book: HOLDS
- **Data:** my same-contract returns and carry equal the lab's in every market up to March 2024.
- **Fill:** Sharpe is 1.06 filled a day later as claimed, 1.05 with one more day of delay. Nothing hangs on the timing.
- **Market list:** adding the liquid markets the lab removed by hand (rouble, ether, offshore yuan and others) gives 1.23 to March 2024 against
  1.19. Cost limits from 0.03 to 0.25 give 1.13-1.24. With no cost limit at all it falls to 0.74. The limit uses today's costs.
- **Luck:** the same positions held 2-14 years late give a gross Sharpe of 0.39 (median) and 0.76 (95th percentile). Real: 1.33.
- **Market exposure:** against SPY, 10-year bonds and the all-long book, alpha is 8% a year (t 4.4) since 2000 but 2-3% (t 0.6-0.9) since 2016.
  Holding every market long made Sharpe 0.44 since 2016; the book made 0.39 (mine) or 0.49 (lab).
- **Hidden choice:** VIX futures share the equity budget. The claim does not say so. With VIX as its own class an early build fell from
  Sharpe 1.10 to 0.98 overall and from 0.41 to 0.22 since 2016.
- **Few days or markets:** the ten best days are 13% of the profit. Without the ten best markets my gross Sharpe is 1.01. One day was luck:
  +6% on 2015-01-15, when the franc broke its peg. The other side of that trade would have lost as much.
- **Leverage:** my version needs 7.5x gross on average and 21x at most; 73% of it is bonds and short rates.
- 90% range of the lab's Sharpe: 0.74 to 1.43 since 2000, -0.13 to 1.05 since 2016.

## Macro mix: HOLDS, as a MOONSHOT
- **Same-close signal:** the overnight filters use the close they trade at. Using the day before instead makes the lab's own mix slightly
  better (Sharpe 1.10, and 0.75 since April 2024), so this is not where the return comes from.
- **CFTC counts:** the lab assumes six days. Counts came out weeks late in the 2013, 2018-19 and 2025 government shutdowns. Delaying them (my approximate
  dates) leaves the lab's mix at 1.09.
- **Costs decide it:** at 2x costs my mix has Sharpe 0.62 overall and 0.29 since 2016. The lab has 0.65 and 0.42.
- **What carries the recent years:** the overnight family. Without it my mix has Sharpe 0.58 since 2016 instead of 0.73. That family is
  long stocks and metals at night, and needs futures fills at the open and close at about 0.5 bp a side.
- The "1x" series is the 10% series divided by a fixed 7.6, the lab's estimate. It is an average, not a cap: the lab's own peak is 22.5x, about 3x
  after the division. I checked the arithmetic, not the 7.6.

## Not checked
- Bars after March 2024: I used the lab's rebuilt proxy prices. I read how they are made and found no future data, but did not rebuild them.
- Delisted futures are missing from the source, so the size of that bias is unknown. Old costs (2x, 3x) are an assumption.
- The delayed-signal luck test on the mix (the lab did not run it either).
- My mix uses my own rule versions in each family (fewer than the lab), so gaps in single families are expected.

## My mistakes on the way
Sunday-evening bars first broke my returns, and weekend bitcoin rows first removed Mondays from my ETF series. Both are fixed; every number above is
from after the fixes.

## Files
`data1.py` (add `wide` for the full market list), `mybook.py`, `mymix.py`, `tests.py`, `tests2.py`, `run.sh`. No corrected series is needed. My rebuilt series:
`returns_trend_carry_1x_review.csv`, `returns_trend_carry_vol10_review.csv`, `returns_macro_mix_1x_review.csv`,
`returns_macro_mix_vol10_review.csv`; `..._latefilter.csv` has the later overnight filter and the delayed CFTC counts. About 20 rebuild versions run.
