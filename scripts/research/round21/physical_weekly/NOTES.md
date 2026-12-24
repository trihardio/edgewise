# physical_weekly notes (round 21, swarm run)
- 07:20 New keyless find: `agtransport.usda.gov` (Socrata, no key, robots open): export sales by country 1999 on (corn, soybeans, wheat), grain inspections by buyer and port 1983 on, barge
  rates and tonnage, vessels in the Gulf, ethanol stocks 2010 on, railcar bids, cash grain bids, reefer truck rates 2000 on, rail carloads 2017 on. `fetch.py`.
- Broiler hatchery and crop progress texts from USDA ESMIS as first printed: `f_esmis.py`.
- Closed to scripts: www.eia.gov, nass.usda.gov, Baker Hughes, DBnomics API (robots). Substitute for rigs and refinery runs: LSE calendar actuals on disk (round 20).
- Engine `lib.py`: futures returns of round 20's reviewer (fut.parquet to 2026-12-21), signal close t, fill close t+1.
- 07:55 `crops.py` (73 signals) and `roll.py` work. Inspections 13w/26w against the season: net Sharpe 0.51-0.59 for 1990-2026, positive in every period; export sales 26w 0.89 (2003 on). Rolling choice from all 73: 0.65-0.72,
  5.8-6.7% a year above bills at 1x, dd 17-24%, 23-26 0.75-0.87. So the crop part of the Physical book now has a feed without a key. Buyer breadth, new buyers, cancellations, barge tons: nothing.
- Next: `others.py` (ethanol, reefer trucks, rail loads, basis), hatchery, crop progress, rigs; then one book.
- 07:55 `others.py`, `oil.py`: reefer truck rates to truckers, rail loads to rails, steel, oil, copper, rig counts, EIA first prints 2017 on, basis: nothing (within -0.9..0.9, no pattern). Ethanol stocks tight to corn 0.24-0.33 (2014 on), weak.
- `crops2.py`: flow blend on four crops 0.60 (1991-2026), with soybean flow also on meal and oil ("flow on six markets") 0.66, 2x 0.58, positive in every period; still 0.48 a month late; 0 of 200 time shifts reach it (best 0.37).
- `firstprint.py`: archived Monday reports (52 copies 1999-2026) against today's data. Then hatchery and crop progress (downloading, `esmis.log`), then the combined book.
- 08:30 Today's inspections are 4% above the first print (median; worst twentieth 29%), second print 0.2% (`firstprint.py`), so the rule leaves the newest week out (lag 12 days). Book then: 5.5% a year above bills, Sharpe 0.62, 2x 0.53,
  no best year 0.53, dd 19% (`book.py`, returns_grain_flow.csv). With round 20's gas and leads (`combo.py`) 6.6%, 0.77, but 0.0 since 2023. Calendar spreads: gross 0.56, dead after costs. Flow with the curve agreeing beats disagreeing in 6 of 6 definitions.
- `farm.py` NEW: inspections 26w against the season to fertilizer shares less S&P 0.86 (2006 on, every period positive), machines 0.46 (1995 on, every period). Looking deeper in `fert.py`: more names, placebo industries, shifts.
- 08:42 Crop progress and condition (1995 on, as printed) -> nothing either way (best 0.35, wrong sign). Hatchery -> nothing. Curve sizing adds 0.65% a year, t 1.2: left out. Fresh days since 15 July 2025: claimed book -5.6%.
- 09:00 `fert.py`: grain exports lead the shares that sell to grain farmers. Inspections 26w to fertilizer (CF MOS NTR less S&P) 0.69, machines 0.59, all suppliers 0.74 (1995 on). Of 17 farm names not used in the first look 13 are positive, all 6 fertilizer makers among them.
  58 placebo names: median -0.03, sd 0.22, best 0.47. 200 time shifts: best 0.43. Rolling choice over the family 0.62-0.65. `starts.py`: grain book by month of choice 0.61-0.66, by weekday 0.57-0.65.
- 09:20 DONE. `farm_book.py`, `check2.py`, report.md, returns files, trials.csv. Claims: Grain Flow, Farm Suppliers; Grain Chain is the two together.
