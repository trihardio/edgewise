# Review of lab "us_arb": Winter Shield and Snapback Shield (2026-12-23)

## Verdict: both HOLD. Plan on about 19% a year for Winter Shield and 13% for Snapback Shield, not 23% and 17%.
I wrote my own book, sizing, warnings, beta and yearly choice from the claim text before opening the lab's code. The fund files and the
forecasts come from round 19's reviewer, who built them without the lab. The lab uses the same forecasts, so that part is shared.

| 2006 to 21 Dec 2026, after costs | % a year | Sharpe | Worst fall | 2016 on | 2023 on |
|---|---|---|---|---|---|
| Winter Shield, lab | 22.8 | 1.70 | 22.0% | 21.0 | 23.6 |
| Winter Shield, my rebuild | 22.3 | 1.86 | 21.3% | 19.7 | 19.4 |
| Snapback Shield, lab | 16.7 | 1.54 | 21.4% | 16.4 | 18.3 |
| Snapback Shield, my rebuild | 16.1 | 1.64 | 21.3% | 15.1 | 14.7 |
| My 120 shield versions averaged, no choice | 15.1 | 1.48 | 20.0% | | |

Daily correlation of mine with the lab's: 0.94 for both.

Winter by year (mine): 06 +43, 07 +19, 08 +2, 09 +27, 10 +13, 11 +15, 12 +55, 13 +33, 14 +36, 15 +18, 16 +25, 17 +29, 18 +7, 19 +32,
20 +11, 21 +53, 22 -8, 23 +20, 24 +25, 25 +12, 26 +20.

Snapback by year (mine): 06 +34, 07 +14, 08 -1, 09 +24, 10 +10, 11 +10, 12 +32, 13 +18, 14 +24, 15 +11, 16 +22, 17 +20, 18 +2, 19 +22,
20 +7, 21 +37, 22 +1, 23 +15, 24 +24, 25 +8, 26 +12.

## Where the planning numbers come from
Take about 2 points a year off for closed funds that are missing (the lab's figure, not rebuilt by me) and 1.3 points (Shield) or 1.6
(Winter) for 15% tax on dividends. At 30% tax the cost is 2.5 and 3.1 points.

## Tried to break it
"Chain" means the yearly choice was made again under that condition. "Fixed" means one version for all years (mean of three forecasts, ten
funds, 1% tilt, five warnings, 20% volatility): 19.9% for the Shield and 28.1% with the winter. It was picked with hindsight, so read only the change.

| Test | Snapback Shield | Winter Shield |
|---|---|---|
| Costs x2, chain | 12.0% (lab 13.9%) | 16.4% (lab 18.7%) |
| One more day late, chain | 12.9% (lab 11.5%) | 18.0% (lab 16.2%) |
| Without its best year, chain | 15.1% (2021) | 20.8% (2012) |
| Harsher spread estimate (median 0.24% a side against 0.16%), fixed | 12.8% from 19.9% | 18.6% from 28.1% |
| Signal two sessions late, fixed | 14.2% | 20.6% |
| Without the ten most profitable funds, fixed | 17.9% | 24.9% |
| Daily moves capped at 5%, fixed | 20.7% | 28.9% |
| Four of ten slots lose 60% in 2007 and 2008, fixed | 18.6% | 26.6% |
| Forecasts given to the wrong funds, 20 runs, median and best | 2.7%, 4.3% | 4.9%, 7.2% |
| Ten random funds a quarter, 20 runs, median and best | 4.4%, 6.2% | 7.2%, 8.5% |
| Average fund with the same sizing | 6.4% | 9.3% |
| SPY at the same volatility | 6.6% | 7.4% |
| Left after SPY and HYG, 2006 on | 9.6% a year (t 5.8) | 14.4% (t 7.1) |
| Left after SPY and HYG, 2023 on | 0.1% (t 0.0); lab's file 1.6% (t 0.4) | 2.9% (t 0.6); lab's file 4.6% (t 1.0) |

**Future data:** none found. The lab's fund betas and the one warning I recomputed, on data cut at three dates, match. Its scaling of the three
forecasts uses 1999 to 2004 for 2003 and 2004 as well, which is before the claimed years; my version scales on the past only and gives the same result.
**Bad bars:** 17 held days had a dividend over 3%. Replacing the ones that jumped with the average fund changes nothing.
**Fills:** 3,331 entries, none on a zero-volume day. The median fund bought trades $1.4m a day, the lowest tenth $0.6m.

## Is the winter part real or picked after the fact?
It is real in this data, with a thin sample.
- 15 December to 15 February made 5.6% over bills in the average winter (t 6.0, 23 of 25 up). The last ten: 4.2% (t 2.5, 8 of 10 up).
- After SPY, 4.6% a winter is left (t 8.6 on daily data).
- The average fund also rose in the three winters before the book starts: 2000 +5.2%, 2001 +12.6%, 2002 +5.7%.
- With no hint about the season, choosing any 63-day stretch on past years makes 21.7%, and any 46-day stretch 19.8%. Both land on mid November
  to late December from 2008 on.
- The same doubling started at 25 dates through the year makes 15.0% to 21.8%. 12 December is the best and its neighbours are next.
- It beats plain leverage: 1.3x all year makes 20.2% with a Sharpe of 1.57 and a 27% fall. Winter makes 22.3%, 1.86 and 21%.
- Borrowing at bills + 5% still leaves 21.8%. Paying 1% a side on the added part leaves 20.5%.
- Worst fall inside a window at 2x: 12.8% (winter of 2022), then 10.4% (2010).

## Every gap between the two builds
1. **Turnover.** The claim does not say what unit the combined score is in. My first run used the mean spread of all three forecasts. That
   doubled the trading (286 swaps a year against 139) and gave 17.7% and 24.4%, but only 9.2% and 13.0% at 2x costs. The lab uses the two models'
   spread. I switched to that after reading its code. The wiring must use the lab's unit.
2. **Beta.** Mine is against SPY, the lab's is against the average fund and shrunk toward 1. Swapping the lab's beta and warnings in lifts the
   correlation of the fixed version from 0.95 to 0.98.
3. **Book code.** My book on the lab's score gives 20.0% against the lab's 20.9% for the same version (correlation 0.99). I charge for keeping the
   loan at 2x each night and use the holdings' own spread when the size changes.
4. **Yearly picks.** Mine settles on a 2% tilt. The averages above show the choice matters little.

## What Rassam should know
- **The gain over the market has been thin since 2023.** Returns stayed good (15% to 24% a year), but most of it can be explained by SPY and HYG going
  up. Round 19's review saw the same in the parent strategy.
- **The spread is the main risk to the number.** A harsher estimate takes 7 to 9 points off. Record the real bid and ask at every paper fill.
- **Use one of the two, and use it in place of Discount Snapback** (correlation 0.75 and 0.70). They are one bet with less fall.
- **Holdings on 21 December are confirmed:** my book on the lab's score holds the same ten. Five of them (BGR, KYN, NML, PEO, TYG) are energy funds that
  move together (correlation 0.69), so at 2x this winter leans on oil and gas.
- **A new paper book should not copy those ten.** BRW, CLM, NMZ and TYG now rank 52nd to 133rd of 189 and are held only because a swap costs more than
  it gains. A fresh start buys the top ten of the day.

## Not checked
The dead-fund figures (I read that they exist, did not rebuild them), whether each net asset value was public the same evening in the early
2000s, real quotes, broker margin rules for these funds, and the lab's Sydney, tender and rights results.

Files: `book.py` (rebuild), `chain.py` (yearly choice), `stress.py`, `gap.py` (gap to the lab), `final.py`, `now.py`; `run_all.sh` runs all of it.
Returns: `returns_winter_shield_rebuilt.csv`, `returns_snapback_shield_rebuilt.csv` (no haircut taken off).
