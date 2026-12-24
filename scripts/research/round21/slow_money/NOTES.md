# slow_money notes
Data: gold from 1968-06 = Bundesbank Frankfurt fixing (DM/kg, series BBEX3.D.XAU.DEM.EA.AC.C01) over the BIS dollar rate; from 2000 GC=F, from 2004 GLD.
US assets from round19/us_leverage/data/panel.parquet. Shiller PE10 = github datasets/s-and-p-500 (data/shiller.csv). LBMA refused scripts (401 on robots.txt): not used.

## Plan written before any result (2026-12-24)
- Decide at the last close of a month, trade at the NEXT day's close, so returns start the day after that. Costs 0.05% a side (gold/US), 0.12% bitcoin,
  0.40% average a side IDX; borrowed part pays T-bill + 1.5%.
- Rolling choice each January from 1980: among versions whose past fall is at most half the S&P 500's past fall, take the top 5% by past return a year and
  hold their average. That is the mission's own target. No other choice rule is the headline.
- Main number: no bitcoin, gross at most 1x. Bitcoin only from January 2018 (CME futures existed, 3 years of history), reported apart because choosing it is hindsight.
- Compare with S&P 500 with dividends, 60/40, the same assets without signals, the same signals shifted in time, and T-bills.

## Results so far
- run1 (3,888 versions, dollars, SPX/NDX/gold/bonds, plain trend dial): rolling 1980-2026 at 1x 9.7% a year, fall 24.2%, against S&P 11.3% / 55.2%. Sharpe 0.54 against 0.46.
  Up to 1.5x: 10.2% / 25.3%. Misses the target on return. The trend dial (floor 0) lowers falls; the value score adds 0.3% a year.
- idx1 (35 books): dividend-yield baskets beat IHSG and the same pool without the yield in all three periods, but 2020-26 made only 1-7% a year, about rupiah bills.
- run2 (5,376 versions, x2 with 5% bitcoin from 2018; adds breadth of 49 industries, strength tilt, bonds for idle money, Jakarta in dollars): rolling 1980-2026 at 1x
  9.8% / fall 26.4% (S&P 11.3 / 55.2); 2004-26 10.2% / 20.0% against 10.6% / 55.2%. Breadth as a second dial adds nothing (Sharpe 0.60 against 0.64), strength tilt nothing.
- run3 (2,560 versions, x2, rupiah account from 2006): 12.7% / fall 23.7% at 1x, against S&P in rupiah 14.2 / 40.8, IHSG with dividends 8.9 / 60.3, rupiah bills 5.7.
- First run2 used 3.2 GB (all weights in one array); now in parts of 300 versions, 0.6 GB peak.
- Next: a stock sleeve of industries by trend (French 49, daily from 1926; ETFs as the check), choosing the mix by past Sharpe and the size by past fall.
- ind.py (8 sleeves on 49 industries): industry momentum made 18% a year 1980-2003 (S&P 12) but 2004-14 9.9 (7.9) and 2015-26 13.4 (13.5) with the same falls: gone since funds exist. Dropped.
- Next: run4 = one committee of 64 plain mixes, only its SIZE is chosen each January by the half-the-fall rule; same frozen committee in five other home countries as the fresh test;
  btc.py = the four-year cycle (skip one year in four), window chosen from earlier cycles only.
- run4 (committee of 64 shapes, 24 sizes, size chosen each January by half the S&P's past fall): 1980-2026 at 1x 10.7% a year, fall 23.5%, Sharpe 0.60; up to 2x 11.45% / 29.5%;
  S&P 11.3 / 55.2 / 0.46; 60/40 9.9 / 31.4. 2004-26 at 1x 10.0 / 18.5 against 10.6 / 55.2. Without the trend dial 8.8 / 25.1, but since 2015 no dial did better (10.7 against 9.0).
- Next: run5 = luck checks (dial shifted in time, dial replaced by its own past average), without Nasdaq / gold, nine other home countries, rupiah committee.
- run5: dollar committee beats 98.7% of 150 time shifts of its dial on return and Sharpe, 99.3% on fall. Frozen in nine other homes: higher Sharpe than the S&P in local money in 7 of 9,
  smaller fall in 9 of 9, higher return in 6 of 9. Rupiah 2006-26: 13.8% / fall 21.1% against S&P in rupiah 14.2 / 40.8, IHSG 8.9 / 60.3; there the dial cost return (no dial 14.6 / 29.1).
- btc.py: skipping about months 18 to 36 after a halving, window learned from earlier cycles: 78% a year against 51% for holding, fall 61% against 84%; only THREE cycles.
- Next: run6 = final proof. Before running: headline is the chain where each January picks dial (off, half, full) AND size by the half-the-fall rule, both accounts, at most 1x.
- run6 (headline chain, 21 sizes and dials at 1x): dollars 1980-2026 10.7% / fall 23.5% against S&P 11.3 / 55.2; the rule took the full dial at full size every year. Rupiah 2006-26
  13.1% / 24.6% against 14.2 / 40.8; the rule switched the dial OFF every year, so it is a steady mix of gold, dividend stocks, S&P, Nasdaq and bills. First printed S&P line for dollars was wrong
  (it carried the 0.5% drag of the last variant); fixed.
- Next: run7 = random fixed mixes against the rupiah account, decision on other days of the month, bitcoin by cycle against by trend. Then report.
- run7: month's end was the luckiest of six decision days for the dollar account (10.7 against 9.8-10.1), so the claim moves to six slices, one decided every three sessions.
  Rupiah account: 25% of 1,000 random fixed mixes of the same four assets did better on return, 27% on Sharpe: it is spreading, not skill. Bitcoin cycle: 3.4% of random windows did better.
- Next: run8 = the six-slice versions, shift test on them, final files; then report.md.
- run8 (claimed): dollars 10.1% / 22.6% 1980-2026 against S&P 11.3 / 55.2; rupiah 12.6% / 25.9% 2006-2026 against 14.2 / 40.8. same.py: dollar 0.81 with Leveraged Engine A.
- DONE 2026-12-24 08:05. report.md, three returns files and trials.csv are written. Nothing left running.
