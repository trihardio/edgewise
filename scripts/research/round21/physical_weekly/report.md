# Weekly physical flows (lab physical_weekly, round 21, 2026-12-24)

## Verdict
Two winners from one free feed without a key, the USDA AgTransport tables. Both are quiet: they beat Treasury bills by 4 to 6% a year at 1x, so size decides what they earn.
1. **Grain Flow**: six grain futures on US grain leaving the ports and export sales. 5.5% a year above bills, Sharpe 0.62, worst fall 19%, 1995-2026.
2. **Farm Suppliers** (new idea): fertilizer and farm-machine shares, hedged with SPY, on the same flow. 4.0% above bills, Sharpe 0.52, worst fall 23%, 2000-2026.

They hardly move together (0.08). **Grain Chain** holds three quarters of each and never more than 1x: 5.4% above bills, Sharpe 0.70, worst fall 23%; 0.79 since 2001, 0.94 since 2023. If only one goes on paper, take that one. It is
not a third claim, it is the two added together.

| Above bills, after costs, rolling | A year | Vol | Sharpe | Worst fall | 2x costs | No best year | to 2009 | 10-17 | 18-26 | 23-26 | Since 15 July 2025 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Grain Flow (WIN) | 5.5% | 9.3% | 0.62 | 19.4% | 0.53 | 0.53 | 0.76 | 0.44 | 0.56 | 0.37 | **-5.6%** |
| Farm Suppliers (WIN) | 4.0% | 8.3% | 0.52 | 23.1% | 0.39 | 0.45 | 0.33 | 0.82 | 0.51 | 1.03 | 0.3% |
| Grain Chain, both | 5.4% | 8.0% | 0.70 | 22.9% | 0.56 | 0.61 | 0.73 | 0.77 | 0.61 | 0.94 | -1.3% |

Grain Chain at 2x: 10.5% a year above bills, fall 41%. At 3x: 15.0%, fall 56%. Grain Flow alone loses half within ten years in 7% of resampled paths at 2x and 37% at 3x.

By year, %. Grain Flow: 95 18, 96 3, 97 -10, 98 6, 99 -2, 00 7, 01 -6, 02 22, 03 -6, 04 19, 05 6, 06 13, 07 20, 08 1, 09 24, 10 34, 11 -10, 12 5, 13 5, 14 5, 15 5, 16 -9, 17 2, 18 -2, 19 -8, 20 41, 21 9, 22 -3, 23 8, 24 11, 25 -5, 26 -1.
Farm Suppliers: 00 1, 01 4, 02 20, 03 -8, 04 -5, 05 8, 06 -4, 07 20, 08 2, 09 -10, 10 11, 11 13, 12 0, 13 9, 14 -5, 15 18, 16 3, 17 -2, 18 -3, 19 -2, 20 21, 21 1, 22 -13, 23 18, 24 8, 25 1, 26 11.

## Rules
A signal known at the close of day t is filled at the close of t+1. Code: `crops.py`, `roll.py`, `book.py` (1); `fert.py`, `farm_book.py` (2). `all.sh` runs everything.
- **Flow against the season.** For corn, soybeans, soft and hard red wheat: grain inspected for export (tons, week to Thursday, 1983 on) over 4, 13, 26, 52 weeks; net export sales, shipments, sales not yet shipped (1999 on). Each value less the
  mean of the same week, plus or minus two, in the five years before, over average weekly exports, over its own 750-day mean size, capped at 2. Above the season = long.
- **When it counts.** Inspections 12 days after the week's Thursday, so the newest week is left out. Sales 8 days after, later in the 2013, 2018-19 and 2025 shutdowns.
- **1. Grain Flow.** 73 versions, with buyers, China, ports, ships, barges and rail premiums among them. Soybean signals also trade soymeal and soyoil. Each January the best third by Sharpe at 2x costs since the start (at least four years, data to 28 December)
  is held at equal risk; the book is set to 10% risk from its last 60 days and cut to at most 1x.
- **2. Farm Suppliers.** Mean of the four crop signals, 18 versions, on four baskets: CF MOS NTR; the same with IPI ICL UAN LXU SQM; DE AGCO CNH TITN LNN; FMC SMG AVD CTVA. Each less SPY by its 250-day beta. Same January choice, 10% risk, at most 1x with the hedge counted.
- **Costs.** Futures: round 19's half spread, commission and rolls, doubled 2000-09, tripled before. Shares: 0.08% a side on both legs, 1% a year borrow.

## Luck checks
| | Real | Shifted signals, whole procedure, 100 times: median, 95%, best | Just holding the same markets |
|---|---|---|---|
| Grain Flow | 0.62 | 0.01, 0.33, 0.51 | 0.14 (correlation 0.13) |
| Farm Suppliers | 0.52 | -0.11, 0.30, 0.45 | 0.31 |

- **Is the yearly choice doing the work?** No. All 73 grain versions without choosing 0.63, a random third 0.49 to 0.74. The flow is the edge, not the picking.
- **Timing.** Grain chosen in any month of the year 0.61-0.66, resized on any one weekday 0.57-0.65. Shares 0.52-0.61 and 0.46-0.54; filled a month late still 0.54.
- **Shares, names.** The first look had CF, MOS, NTR, IPI and DE, AGCO. Of 17 farm names added afterwards 13 are positive on 26-week inspections: all six fertilizer makers (UAN, ICL, LXU, SQM, Yara, K+S, 0.25 to 0.71), four of six machine makers (CNH 0.64, LNN and VMI 0.31, TITN 0.09, TTC -0.03, ALG -0.23), three of five others (SMG -0.29). 58 unrelated names: median -0.03, best 0.47.
- **Shares, honest cover.** Fertilizer and machines were kept after a look at seven baskets. With all nine baskets in the yearly choice, grain traders, barges, rails, meat and ethanol included: 0.48, 0.32 at 2x costs.
- **Not the corn price.** Corn's own trend on the same fertilizer shares: 0.09 to 0.38.
- **First print.** 47 archived Monday reports (1999-2026): today's inspections are 4% above the first print in the middle case, 29% in the worst twentieth; the next week's print is 0.2% short. Hence the 12 days. With the newest week in it the grain book showed 0.67.
- **Sameness** (`same.py`): Grain Flow 0.51 daily with round 20's export crops, 0.42 with its Physical book, which is off paper. Farm Suppliers at most 0.21 with any of 142 files.

## What could break it
- **The newest stretch is bad for Grain Flow**: -5.6% since 15 July 2025, where round 20's archive ended. Round 20 had read only part of that stretch.
- The grain idea is round 20's. Inspections are a new source but mostly the same grain as its shipments. The rule carried over to inspections for 1990-93, never used before, lost (Sharpe -0.47).
- 2010 and 2020 carry a lot of it. Without corn 0.44.
- Signals run half a year: about 60 independent half-years for grain and 50 for shares, not 8,000 days.
- Long side of the shares 0.54, short side 0.17. Potash Corp, Agrium, Terra, Monsanto and Syngenta are missing: Yahoo dropped them.
- Futures after March 2024 are rebuilt prices from round 20's reviewer. Normal grain contracts are $24,000-59,000, so a $100,000 account needs paper or smaller contracts. Three grain funds (CORN, SOYB, WEAT) instead: 3.2% a year, 0.36, fall 31%, 2012 on.

## Dead (net Sharpe)
- **Grain detail:** number of buyers 0.1-0.2, new buyers -0.2, cancellations -0.4, "unknown" buyers 0.1-0.2, barge tons 0, ships waiting 0.2, railcar premiums 0.1, barge freight 0.1-0.6.
- **Calendar spreads on the flow:** 0.56 before costs, 0.36 after, 0.15 at 2x, about 0 since 2010.
- **Curve agreeing with the flow:** better than disagreeing in all six definitions, but it adds 0.65% a year, t 1.2.
- **Crop progress and condition, 1995 on, as printed:** -0.46 to 0.35. **Hatchery eggs and chicks to PPC, TSN, meal, hogs:** -0.3 to 0.2.
- **Reefer truck rates and shortages, 2000 on, to truckers and food makers:** -0.6 to 0.2. **Rail loads 2017 on:** -0.7 to 0.7, no pattern. **Ethanol stocks 2010 on:** 0.05 to 0.4, thin.
- **Rig counts and EIA first prints, Dec 2016 on:** rigs falling to gas -0.9 to -0.5, crude -0.5 to -0.1; refinery runs, imports, products mostly between -0.6 and 0.5; distillate 13 weeks 0.9 on under five years, one of 22.
- **Round 20's gas and share leads added to Grain Flow:** 0.77 over 1998-2026 but 0.0 since 2023.
- **Not tested:** cattle and hog slaughter (the USDA market news site did not answer and its service wants a key).

## Live feed, free, no key
- `agtransport.usda.gov/resource/sruw-w49i.json` (inspections, Mondays) and `/wnn7-29tu.json` (export sales by country, Thursdays). robots.txt open, one request a second. On 24 December they were complete to 17 and 10 December.
- Yahoo for the futures and shares, daily.
- Closed to scripts today: eia.gov, nass.usda.gov, Baker Hughes, and DBnomics by its robots.txt, which round 20 had used.

About 650 versions: 533 rows in `trials.csv`, 73 more of the first run with the shorter inspection lag, and about 45 settings of the yearly choice.
