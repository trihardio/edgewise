# Review: Auction Clock (lab calendar_money): HOLDS

Rule and grid were rebuilt from the claim text before opening the lab's code (`rebuild.py`). Attacks: `attack.py`, `placebo.py`, `extra.py`, `own.py`.

| 2008 to 21 Dec 2026, TLT, close fills | Lab | Rebuild |
|---|---|---|
| Return a year | 10.0% | 10.0% |
| Sharpe / over bills | 0.87 / 0.75 | 0.87 / 0.75 |
| Worst fall | 17.6% | 16.8% |
| Without the best year | 8.6% | 8.6% |
| At 2x costs | 6.3% | 6.3% |
| TMF at a third, 3% borrow, 2010-26 | 12.2%, 16.5% fall | 12.3%, 15.4% fall |

Daily correlation with the lab's file 0.998. Trade stretches 658, 54% up, average +0.27%, t 3.9.

## Gap explained
My first version let own cash earn bills while short and gave a higher return (`own.py`). The lab pays no interest on that cash either, which is stricter. With that rule the
two agree. The last differences are whole shares and the interest day count.

## What I tried
- **Future data:** none found. Shorts never start before the first close after the announcement; January picks use earlier years only.
- **Luck of the days:** 300 calendars moved at random inside each month, each with the full 216-version pick. Median Sharpe over bills -0.31, best 0.24, real 0.74. None matched it.
  Moving every month by the same number of sessions fades the gross Sharpe smoothly on both sides of the true day (1.06; 0.81 one early, 0.61 one late).
- **Pick size:** best 1, 5, 20, 60 and all 216 give 8.9, 9.8, 10.0, 10.0 and 9.1%. The pick of 20 is not doing the work.
- **Market exposure:** average weight 0.12, beta 0.09, alpha 8.6% a year, t 3.2. By month (228) t 3.9. The best 12 months give 47% of the excess.
- **Second price source:** the same positions on constant-maturity Treasury yields (10, 20, 30 years) are also positive, Sharpe 0.97 to 1.25 before costs. Not a fund-price error.
- **TMF borrow:** at 6% and 10% instead of 3% the return is 12.0% and 11.5%. The real fee is NOT_CHECKED.
- **Dividend tax:** dividends received while long are 0.18% a year, so withholding is worth about 0.05% a year at most.

## What to know before trading it
- **Recent years are thin.** 2022-26 made 7.2% a year, Sharpe over bills only 0.28. The long side earned 0.7 bp a day before costs in those years, against 5.8 to 12.0 in earlier eras.
  The short side still worked (9.2 bp). 2011-18 made 3.5% a year; there the short side lost.
- **Timing:** one session late 4.1%, next open 5.1%, previous open 9.3%, one session early 7.3%.
- **Costs** take 3.8 points a year (68 times turnover).
- **The claim's list of next auctions leaves out 21 January 2027** (10-year inflation-linked). Most of the 2027 picks use inflation-linked auctions. `live.py` prints it.
- The grid was drawn after seeing 2002-26, as the lab says. That cannot be repaired; only paper trading tests it.

## NOT_CHECKED
Japan, the sample before 2002, the 2x TMF path with whole shares, and the lab's bootstrap.

## Source note
My first run downloaded prices from Yahoo by script before I had read the brief's robots.txt rule; Yahoo closes that page to scripts. It also fetched one FRED file without
reading robots.txt. I deleted those files and every result built on them. All figures here use prices and bill rates saved in round 19 (originally Yahoo and FRED), so the fund prices are
the lab's own source. Auctions were fetched afresh from fiscaldata.treasury.gov and home.treasury.gov, which allow it.
