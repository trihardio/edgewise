# Own the right Nasdaq stocks (round 22, lab ndx_rotation, 2026-12-24)

**Verdict: one MOONSHOT, "Strongest Few". Choosing 10 to 15 Nasdaq-100 stocks does not beat QQQ, whatever the facts. Owning only the few strongest did: 36.6% a year in the
rolling proof, 2014 to 21 December 2026, against 18.0% for QQQ with dividends and 25.8% for QQQ held at the same swings. Three stocks (Nvidia, Tesla, Micron) made nearly all of the extra.**

## The rule (simple form, `rule.py`, closes only)
1. Every evening rank the Nasdaq-100 members of that day three ways: six-month return; the same without the last month; and the average daily move of the five months before the last one that QQQ does not explain (126-session beta), divided by its own one-year swings.
2. The money is in five parts, one for each weekday. When a part's turn comes, each ranking names its three strongest. A stock already held stays while that ranking has it 9th or better.
3. A third of the part to each ranking, a third of that to each name; weights then drift. Add all parts up, drop places under 3%. Buy and sell in the next session (open or close makes no difference). That leaves about six names; the largest is often 30%.
4. No stop is needed. A far one, 30% under the best close, cost 3 points a year and cut the worst fall from 43% to 38%. Stops of 15 to 25% on the rolling form cost 5 to 11 points.

**Rolling form (the claim):** 522 versions of the same idea (which strengths vote, 3 to 15 names, every 5, 21 or 63 sessions, how late to sell, equal or size weights, all members or the 40 largest). Each January the best five by Sharpe since 2011 trade the next year.
In 2014 it ran mostly five names a ranking, in 2015 mostly three, and from 2016 on every version it chose had three. For 2027 it would run five six-month versions, all with three names.

| | A year | Sharpe | Worst fall | QQQ at the same swings |
|---|---|---|---|---|
| **Strongest Few, rolling, one account, after costs** | **36.6%** | **1.03** | **40%** | 25.8% |
| QQQ with dividends | 18.0% | 0.79 | 35% | |
| at 2x costs / filled at the next open / ten sessions late | 36.0 / 36.7 / 36.5% | 1.02 | 39 to 40% | |
| no name over 25% | 33.5% | 0.99 | 40% | |
| only versions with five names or more | 28.8% | 0.90 | 40% | 24.4% |
| half always, half by the Crowd Clock (money in leveraged funds) | 29.7% | 1.05 | 33% | 21.1% |
| Simple form, fixed (chosen with hindsight) | 40.2% | 1.06 | 43% | 27.0% |

| Year % | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Strongest Few | 31 | 20 | 43 | 45 | 6 | 26 | 143 | 18 | -21 | 54 | 8 | 60 | 115 |
| QQQ | 19 | 9 | 7 | 33 | 0 | 39 | 48 | 27 | -33 | 55 | 26 | 21 | 11 |

Green days 55%, weeks 58%, months 62%, the same as QQQ. Worst day -12.9% (16 March 2020), worst month -28.6%. It is not a green-every-day strategy.

## Luck checks
- **40 shuffles** (each company gets another company's strength history, same yearly choice, 24 versions): 14.5% a year on average, best 19.4%. The real one with those versions: 36.4%.
- Alpha over QQQ 14.3 points a year, t 2.4; also over the US momentum factor 12.8, t 2.4. Resampled quarters: ahead of QQQ at the same swings in 91% of draws. Three-year stretches: 3% lose money, 20% fall over 40%, 3% fall over 50%.
- Choosing by information ratio, alpha or growth, 5 or 20 versions: 33 to 39% a year. On the last three years only: 26.7%.
- Both halves were ahead at equal swings: 5 points in 2014-19, 18 in 2020-26.

## What could break it
- **Few winners.** Without Nvidia 27.7%; without Nvidia, Tesla and Micron 18.0%, no edge. The yearly choice was free to pick others and found nothing as good.
- **2021 to 2025 was a draw:** 20.0% a year, alpha 4.8, t 0.5. Without 2020: 30.2%. Without 2020 and 2026: 24.2% (QQQ 16.2%).
- **It is not a law.** On the 400 largest US companies outside the index, dead ones included (`outside.py`): 15 to 18% against 10% for random names, but behind SPY at equal swings, and fewer names is not better. Nasdaq-100 in 2007-10 (54% of names have a price): 10.6 to 12.3% against 6.1% for the index, t 0.8.
- I saw "fewer is better" on the whole history before I built the rolling grid. About 5,555 versions were looked at in this lab.
- A 30% place in one stock can gap 30% in a night. Taxes are not counted. Prices of companies that died before 2016 often miss days, and their dividends are missing (this understates).

## As picks (4,147 looks, places of 3% or more, simple form)
| Next 21 sessions | Up | Average | QQQ | Ahead of QQQ | When wrong |
|---|---|---|---|---|---|
| all | 57% | +2.6% | +1.4% | 52% | -7.8% |
| places of 20% or more | 61% | +4.4% | +1.7% | 54% | -8.4% |
| any member of the index | 56% | +1.3% | +1.8% | 47% | -6.6% |

The gap to QQQ is 1.4% a look, t 3.1 with overlap counted, positive in 10 of 13 years. A whole stay lasts 54 sessions: 61% won, +9.3% on average (QQQ +3.8%), loser -8.9%, winner +20.9%.
**Evening of 21 December 2026** (`data/picks.json`, with reason and stop): MRNA 36%, REGN 31%, PANW 12%, ADP 10%, ROP 7%, WDAY 5%. Two thirds sit in two drug makers.

## What is dead, with numbers
- **Ten names by any fixed mix** of strength, closeness to the high, report surprise, profit quality, growth, issuance, insiders: 3 to 13 points a year behind QQQ at equal swings in 2019-26. Ten random names: 4.5 behind in 2011-18 and 6.6 in 2019-26; equal weight of all: 2 to 3 behind. The ten largest: 1 ahead, t 0.5 to 1.
- **One fact at a time (112):** best rank correlation with the next month 0.04, t 2.7 (cash flow and free cash flow on assets). Insider net buying t -0.7. Closeness to the high t 1.5.
- **Machine ranking:** ridge on members only loses 2 to 11 points a year at equal swings; ridge taught on all US companies over $2bn ranks a little (0.01 to 0.036) but its rolling choice has alpha 0.
- **Best 15 minus worst 15:** Sharpe 0.4 at most. **Trend book with slow exits:** best t 1.0. **Market gates** (200-day average, swings): a limit on swings lifts Sharpe by up to 0.09 on QQQ and by less on the picks; the 200-day average lowers it.
- **Day hedge:** the leaders' extra return comes at night (11 of 13 years), but shorting the index by day costs more than it saves (0.84 at 1 bp a side).
- **Avoid list:** the 20 weakest by strength and cash earnings trail the average member by 4 points a year in both halves, t -1.5. Good as a warning, not proven.

## Sameness and live feed
- `same.py`: closest is Leveraged Engine A, 0.68 daily (0.64 weekly), then Engine B 0.63 and Slow Dollar 0.61. Under 0.7 by a hair: count part of it as the same Nasdaq bet.
- **Feed:** Yahoo daily adjusted closes for the members and QQQ, and the member list with its change dates (Nasdaq press releases, Wikipedia). `rule.py` rebuilds the list from closes alone and matches the research on three evenings.

## Faults found
- `config/universe/ndx100.csv` and `ndx_history` miss the change of 21 December 2026 (in: ANT, GM, HLT, KMB, MDLN; out: ALNY, CRWV, DXCM, MCHP, ODFL).
- `round19/us_factory/data/yh.parquet`: QQQ is missing or frozen on 63 days from 14 September 2026, and `us_fundamentals/lib.py etf()` turns missing days into 0. QQQ's 2026 reads 16.6% instead of 10.9%. SPY and BIL are fine.
- The same panel overstates LRCX and CTAS dividends before their 2024 splits and flips MNST around its 2026 split.

## Run
`members.py walk.py map.py build.py check.py feat.py feat2.py`, `strong.py 63 | 21 | 5`, `votes.py`, `book.py`, `final.py`, `final2.py`, `final3.py`, `null.py 1 20`, `outside.py`, `picks.py`, `rule.py`, through `run.sh`.
Returns: `returns_strongest_few.csv` (the claim), `returns_strongest_few_simple.csv`.
