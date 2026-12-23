# Forex and commodities from new facts (lab macro_new, round 20, 2026-12-23)

## Verdict
One winner: the **Physical book**. It trades what is physically scarce: crops on US export sales, natural gas and gas shares on storage
against the weather, and oil and copper on the shares of the firms that ship and dig them. At no more than 1x gross it made **6.3% a year above
T-bills** in the rolling chain 1998-2026 (Sharpe 0.81, worst drawdown 14.9%). It is quiet, so size decides what it earns: at 20% volatility it
made 15.9% a year with a 42.7% drawdown. It does not resemble any round 19 book (highest correlation 0.18).

The new find inside it is the **USDA weekly export sales** data, 1990 on, which no earlier round had. Fresh evidence for it is thin, see below.

| Above T-bills, after costs | A year | Vol | Sharpe | Drawdown | 2015-26 Sharpe | 2x costs | Without best year |
|---|---|---|---|---|---|---|---|
| **Physical book, at most 1x gross (WIN)** | 6.3% | 8.0% | 0.81 | 14.9% | 0.96 | 4.9%, 0.64 | 0.71 |
| Same, 10% risk (gross 1.2x, at most 3.5x) | 8.2% | 10.4% | 0.81 | 23.7% | 1.01 | 0.65 | 0.73 |
| Part: export crops, at most 1x | 5.9% | 8.4% | 0.73 | 24.3% | 0.48 | 0.60 | 0.63 |
| Part: gas tightness, 10% risk, 2015 on | 3.2% | 9.8% | 0.37 | 38.8% | 0.37 | 0.25 | 0.17 |
| Part: share leads, 10% risk, 2010 on | 6.1% | 10.7% | 0.61 | 33.2% | 0.87 | 0.54 | 0.52 |
| Book plus currencies, 10% risk | 10.0% | 10.3% | 0.97 | 23.7% | 1.03 | 0.74 | 0.91 |

The last row needs 3.6x gross on average (7.3x at most) and futures-style financing: a 1% a year mark-up on currency swaps takes the currency part
from 0.88 to 0.29. It is not a claim.

By year at 1x, %: 1998 -2, 99 1, 2000 5, 01 -9, 02 5, 03 14, 04 -3, 05 2, 06 7, 07 37, 08 1, 09 8, 10 27, 11 0, 12 2, 13 6, 14 6, 15 14, 16 10, 17 -2,
18 3, 19 4, 20 21, 21 19, 22 18, 23 5, 24 -5, 25 1, 26 7. Until 2010 it is crops only; leads join in 2010, gas in 2015.

## Rule
Engine: `phys.py`. A signal known at the close of day t is filled at the close of t+1.
1. **Crops** (corn, soybeans, meal, oil, two wheats, cotton, rice; beef and pork exports for cattle and hogs). Weekly report, week ending Thursday, used
   from the Friday eight days later. For net sales over 1, 4, 13, 26, 52 weeks, shipments over 4, 13, 26, 52 weeks, and unshipped sales (level, 4 and 13 week
   change): value less the mean of the same week, plus or minus two weeks, in the five years before, over average weekly exports. Divide by
   its own 750-day mean size, cap at 2. Above the norm = long. 17 versions with four blends.
2. **Gas**: weekly storage change less what degree days and the season explain (five-year rolling regression), summed over 1 to 26 weeks, plus storage
   against the norm and degree-day anomalies: 16 signals. Tight = long. Traded on the front gas future and on baskets of US producers, Canadian producers,
   coal, pipelines, gas users and utilities, each less its share index by beta: 112 versions.
3. **Leads**: 10, 21, 63 and 126 day moves of dry-bulk, oil, gas, copper, gold, farm shares and the S&P 500 give the direction for oil, gas, copper, precious
   metals or grains, raw or after removing the commodity's own part: 72 versions.
4. Each January every part keeps the best third of its versions (positive so far, judged at 2x costs, data to 28 December), equal risk each. Parts get equal
   risk from their last 60 days or so of volatility. Total gross is cut to 1.

Costs: round 19's half spread, commission and rolls per market, doubled for 2000-09 and tripled before; shares 0.08% a side on both legs, 1% borrow.

## Luck checks
- All signals shifted in time and the whole yearly choice repeated, 60 times: median -0.09, best 0.36, against 0.81.
- Holding everything the book can touch at equal risk: 0.08 (correlation with the book 0.20).
- Export signal is not price trend: trend on the same crops 0.05, alpha t 4.3. Signals dealt to the wrong crops: 0.44, so part of it is common to all crops.
- Later fills: one week 0.65, two weeks 0.59. All, best tenth, or 1x judging instead of best third: 0.74 to 0.80.
- Numbers are as printed: archived copies of the corn page from 2004, 2010, 2017 and 2022 match today's history in 99.4-100% of weeks.

## What could break it
- **Hindsight about ideas.** The three parts were kept after about 14 families were tried. The honest cover is `mix3.py`: all 619 versions, failures included, chosen
  each January: Sharpe 0.87 for 2008-26, 0.54 at 2x costs. Putting only the failed metal part back in the book: 0.71.
- **Fresh proof is thin.** The export rule was frozen, then read on July 2025 to October 2026: Sharpe -0.06 averaging the crops with data, 0.64 with each crop a fixed
  eighth. The free key had run out, so weeks after the 2025/26 marketing year are missing. Beef and pork, not used to find it: -0.02.
- Nothing from 1998 to 2004 (0.20 at 1x). 2007 and 2010 carry the first half.
- Signals overlap for a quarter or more: count about 115 independent quarters, not 7,300 days.
- Gas lost a quarter of its capital in 2017 on all versions. US producer list is today's names; the FCG fund, dead names included, gave 0.54 against 0.71.
- Futures prices after March 2024 are rebuilt from Yahoo and cash data.
- Size: ordinary crop contracts are $24,000-59,000. Micro contracts or paper are needed for a $100,000 account. Three grain funds instead of futures: 0.28
  against 0.52 for the same three futures.

## Dead, with numbers (net Sharpe)
Observed and forecast weather for gas and crops about 0; US drought 0.25-0.40, not in the rolling choice (-0.01); WASDE tables best 0.25; El Nino 0; weather premium 0;
river level 0; petroleum stocks -0.67; central bank moves to shares, bonds and country funds -0.28; rupiah timing 0.17 against 0.22 for always holding it; LME stocks -0.14; cattle on
feed best 0.12; cold storage about 0 (butter 0.9 before costs, -1 after); economic surprises 0; tanker shares -0.4.

## Live feed, all free
- Export sales: USDA FAS open data (`api.fas.usda.gov`), Thursdays. The public DEMO_KEY allows 10 calls a day, which covers ten products a week. An own free key needs a sign-up:
  Rassam's call. The old history pages stopped answering here; the archived copies end in June 2025.
- Gas: EIA weekly storage history file (Thursday) and NOAA degree days (daily). Prices: Yahoo for futures and shares.

## Files
`phys.py` (book), `phys2.py` (checks, returns), `t_esr*.py`, `p_esr.py`, `f_esr*.py` (export sales), `t_ng*.py`, `t_gasstk.py`, `t_lead.py`, `mix3.py`, `trials.csv` (911 versions).
`returns_physical_book.csv` is the claim; `returns_physical_book_risk10.csv` and `returns_export_crops.csv` are the same bet, for reference.
Run order: `f_esr.py`, `p_esr.py`, `t_esr3.py`, `t_ng1.py`, `phys.py`, `phys2.py`.
