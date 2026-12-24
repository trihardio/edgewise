# Commodity picks (lab picks_commodities, round 22, 2026-12-24)

The task said that a third attempt had left work here. The folder did not exist, so everything below was built from zero in this run.

## Verdict
**Ranking commodities against each other hardly works in the West; combining many weak facts, each commodity on its own evidence, does.** As single calls the picks stay modest: about 55 of 100 are right after 60 trading days.

| Over cash, after costs, yearly choice from earlier years only | A year | Sharpe | Worst fall | 2x costs | No best year | 2010-17 | 2018 to Mar 2024 | Since Apr 2024 |
|---|---|---|---|---|---|---|---|---|
| **1. Commodity Mix, version that can start today (WIN)**, 26 markets, 1995-2026, at most 1x | 5.2% | 0.73 | 19.8% | 0.56 | 0.69 | 0.22 | 0.63 | 0.89 |
| Same with the futures curve (needs a year of recorded curves first) | 6.4% | 0.86 | 14.2% | 0.68 | 0.82 | 0.41 | 0.84 | 0.80 |
| **2. China Commodity Ranks (MOONSHOT: thin sample)**, 62 products, July 2019 on, at most 1x | 4.6% | 0.80 | 9.9% | 0.68 | 0.52 | - | 0.55 | 1.16 |
| 1 and 2 together, each at 1x, June 2019 on | 11.6% | 1.18 | 13.0% | - | 0.94 | - | 1.07 | 1.35 |

The two move together 0.10 a day and 0.21 a week. Green days / weeks / months: mix 53 / 57 / 58%, worst day -2.9%; China 53 / 56 / 58%, worst day -2.4%; both 55 / 59 / 66%.

By year, %. Mix today: 95 7, 96 8, 97 -1, 98 9, 99 6, 00 17, 01 -2, 02 4, 03 10, 04 7, 05 7, 06 14, 07 15, 08 8, 09 8, 10 13, 11 -8, 12 -7, 13 4, 14 14, 15 -2, 16 3, 17 -6, 18 -7, 19 -4, 20 15, 21 10, 22 3, 23 6, 24 10, 25 15, 26 0.
With the curve: 95 4, 96 13, 97 -2, 98 14, 99 8, 00 16, 01 4, 02 6, 03 14, 04 11, 05 11, 06 14, 07 8, 08 9, 09 5, 10 17, 11 -5, 12 -4, 13 5, 14 11, 15 1, 16 -1, 17 -1, 18 -4, 19 0, 20 9, 21 12, 22 9, 23 5, 24 11, 25 15, 26 0.
China: 19 -4 (half a year), 20 16, 21 2, 22 7, 23 -6, 24 4, 25 5, 26 11.

Size (mix with the curve): 10% risk, at most 3x: 8.9% a year, fall 23%. 15% risk: 13.0%, 33%. 20% risk, at most 5x: 16.9%, 42%, half lost within five years in 0.5% of resampled paths. The version for today at 10% risk: 7.2%, fall 34%. Leverage is not the edge.

## Rules
A signal known at the close of day t is filled at the close of t+1 and earns from t+2. Futures returns over cash. Every weight is the average of the last ten daily targets, so no start day is favoured.
1. **Commodity Mix** (`sig.py`, `combo.py`, `chain.py`, `west3.py`, `nocurve.py`). 162 versions of ten kinds of fact: own trend (21 to 252 days, averages, channels), 12-month strength against the others, value, trader positions, season, skew, calm,
   goods in store (grain exports and sales, gas stocks against weather, copper stocks), and four kinds that need the curve (carry; carry against the same season of three years before; front against next contract; trend and curve agreeing).
   Each January every family takes its best third by Sharpe at 2x costs since the start (at least four years, data to 28 December, only versions above zero). Each family's book: equal risk a market, 10% risk from its last 60 days, at most 1x. The mix is the plain
   average of the families that hold something, scaled the same way. A family that never made money holds nothing: season, skew, calm and reversal never got in.
2. **China Commodity Ranks** (`china.py`, `cn_chain.py`). The contract with most open interest, rolled forward only, out two months before delivery, 10,000 lots a day at least. Rank all products from -1 to 1 on each fact. Each January the best third of the ranked price facts
   **on Western data of earlier years** is traded in China for the year. Equal risk, 10% risk, at most 1x. The Western choice was led every year by front against next contract over a year, 12-month trend over risk and closeness to the year high.
- **Costs.** West: round 19's half spread, commission and rolls, doubled 2000-09, tripled before. China: one full tick plus 1 basis point a side (1.4 to 9 basis points), both sides at each roll, no fill when a contract is locked at one price.
- **Positions reports** count from the Friday they came out; the shutdowns of 2013, 2018-19 and 2025 and the 2023 outage later still.

## Luck and honesty checks
- The whole yearly choice repeated on wrong signals: 1 to 10 years late, best of 50 0.38; dealt to the wrong commodity, best 0.45; real 0.84 from 2000. Version for today: best of 40 0.33 and 0.48, real 0.73.
- China, real 0.80: the same signals 120 to 900 days late do as well in 3.3% of 300 tries, dealt to the wrong products in 1.0%. Holding every product 0.48; in the West 0.32 with a fall of 52%.
- Positions of 2015 and 2024 are identical to 1e-8 when all later data is removed. Filled a week later 0.81, a month later 0.65 (West); a month later 0.75 (China).
- Best tenth or every profitable version instead of the best third: 0.88 and 0.87. Leaving out any one family: 0.77 to 0.90. Without the best three markets 0.73; no market gives more than 8% of the gain.
- China chosen on its own past: 0.53 to 0.61. Chosen on Western evidence: 0.66 on the same years. Other ways to choose: 0.67 to 0.80.
- Sameness: mix for today 0.48 with round 19's Trend-carry (not on paper), 0.45 with Grain Flow, 0.42 with the Physical book (off paper), 0.07 with Farm Suppliers; China at most 0.25 with any of 216 files. Beside Trend-carry the mix with the curve keeps 3.1% a year (t 2.5), beside Grain Flow 4.9% (t 3.5), beside Trend-carry, Grain Flow and the Physical book together 1.4% (t 1.2).
- 410 versions in `trials.csv`.

## The picks as picks, and how to show them
- **Agreement is what makes a commodity pick better, in both markets.** After 60 trading days, at month ends:

| | West 1995-2026 | China 2019-2026 |
|---|---|---|
| Families split | right 51%, +0.7% | 50%, 0.0% |
| Nearly all agree, buy | **57%, +2.9%** (win +12%, loss -10%) | **59%, +3.2%** (win +12%, loss -10%) |
| Nearly all agree, sell | 56%, +0.4% | 53%, +0.2% |

- **Show buys and "avoid". Never a short:** sells earned nothing in either market (0.08 and -0.02). The five strongest each side after 5 days are coin flips (51%, 0.0%); the horizon is a quarter.
- The agreed buys as a book of their own: West 0.67, fall 41%, 4.1% a year beyond holding everything (t 3.0) but only 0.15 in 2010-17; China no better than holding everything (0.51 against 0.50). Use the list to explain the book, not in place of it.
- **When there is no agreement, show the range and the risk, no arrow.** An 80% range from today's swings was right 79% of the time in the West for a week, a month and a quarter (76 to 82% by market for a month; worst year 2008, 59 to 68%), 83% in China.
  `today_west.csv` holds votes, position and ranges per commodity. On 21 December: buy soybeans, soybean meal, cotton; avoid palladium, lean hogs, feeder cattle; gold (-0.2) and WTI (+0.2) no opinion, a month's range of 9% and 14% either way.
- A stop does not help: one, two or three weekly swings give the same average (+0.20 to +0.22% against +0.22% without, 20 days, 2010 on).

## What could break it
- 2011-12 and 2017-19 lost money. 2010-17 pays 0.22 (0.41 with the curve). Trend carries most of it, and trend can be flat for years.
- The goods-in-store family was found by rounds 20 and 21 on the same years. Without it the mix with the curve is 0.77.
- The list is today's 26 contracts, 62 products in China. Contracts that died early (pork bellies, lumber) are missing.
- After March 2024 no free source keeps expired Western contracts. Returns from then on are those of real funds (17 markets) and Yahoo fronts with the roll day repaired (6); gasoil and orange juice end. That stretch ran without any curve fact.
- Size: at $100,000 the average position is about $4,000. Only funds and the smallest contracts fit. The same positions in 17 funds, 2012 on: 0.44 against 0.64 for futures; buys only 0.35.
- China: 7.4 years, two of them losing, without its best five products 0.40, and hard to reach for a foreign private account. Paper only, unless a broker offers the products open to foreigners.
- Count about 125 independent quarters in the West and 30 in China.

## Dead (net Sharpe)
- **Ranked against each other, West:** carry -0.51 to 0.40 (best: against the same season), trend -0.12 to 0.46, front against next 0.08 to 0.47, value 0.02 to 0.33, traders' positions -0.98 to 0.32, season -0.37 to -0.03, skew at most 0.05, reversal -1.2. Together 0.44, 0.0 to 0.2 since 2010. Ranked inside groups -0.21.
- **Gold:** real yields 0.02 to 0.16, dollar -0.12 to 0.28, its own part after both 0.36 at best, best of 16 versions. No edge.
- **Producer currencies** -0.74 to -0.08. **Linked pairs** (crush, cracks, wheats, gold and silver) -0.47 to 0.19. **USO against USL, UNG against UNL** -0.35 to 0.31, -0.7 for the best since April 2024. **Copper stocks** 0 to 0.14.
- **China, new facts:** open interest, volume, churn, night against day session, close against settlement -0.94 to 0.49; the day part of the 12-month move 0.78, no better than the whole move.

## Faults found
- **Prices of rounds 19 to 21 after March 2024 are wrong for several commodities.** Against real funds: gas 37% a year apart in 2025, 15 to 30% the other way in 2026 (weekly correlation 0.60); wheat 14% too high in 2025, corn 16% in 2024; lean hogs correlation 0.36 in 2025; cocoa, cattle and hogs have no price before 2025.
  Grain Flow with its own weights since April 2024: 1.3% as handed in, 9.3% on fund prices, 4.6% on repaired fronts. Its bad stretch since 15 July 2025 stays: -5.1% to -6.4% against -5.6%.
- eastmoney's price host forbids scripts in robots.txt. Seven probe requests went out in the same command that read the file; nothing from it was kept.

## Live feed, free, no key
- Yahoo: funds, front futures, and **every listed single contract** (CLG27.NYM, ZCH27.CBT, with history from its listing). Record the first two contracts of each market daily from now on: carry counts at once, front against next after a year, the season comparison after three.
- CFTC public reporting service (Fridays), USDA AgTransport (Mondays, Thursdays), the gas and weather feeds of the gas book, Westmetall for copper stocks.
- China: Sina's futures service, every contract, same evening; no key; its robots.txt does not close it.

## Files
`all.sh` runs everything in order. Returns: `returns_west_mix_no_curve.csv` (claim 1), `returns_west_mix.csv` (with the curve), `returns_china_picks.csv` (claim 2), `returns_world_half_half.csv`, `returns_west_mix_funds.csv`, `returns_west_buy_list.csv`, `returns_china_buy_list.csv`.
