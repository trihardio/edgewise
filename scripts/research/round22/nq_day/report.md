# Lab nq_day: Nasdaq futures inside the day (round 22, 24 December 2026)

**One survivor, tier WIN: the Nasdaq Day Book.** Whole micro contracts (MNQ, MES), $100,000, 1x by day and 1x by night, after costs, weights from earlier years only:
**25.3% a year, Sharpe 2.19, worst fall -10.5%** (January 2020 to 22 December 2026). On 2023-26, which the new pieces never saw while they were built: **18.3% a year, Sharpe 1.93**.
T-bill interest on the unused cash is not counted. It is not 99% accurate: 50% of days, 64% of weeks, 74% of months and 86% of quarters are green.
An average green day is +0.52%, a red one -0.34%, the worst -4.99%.

## Rule
Session = New York 09:30-16:00, five-minute bars. Every decision uses a closed bar and fills at the open of the next one. Noise = 14-session mean of |close / 09:30 open - 1|, per minute of the day.
1. **Band (NQ, ES).** Upper line = max(open, yesterday's 16:00 close) x (1 + width x noise), lower line = min(...) x (1 - width x noise). Every 30 minutes, first check 10:00, last entry 15:30:
   long above the upper line, short below the lower one, out when price closes on the wrong side of the session VWAP, flat at 16:00. Average of 24 versions: start 0, 5, 10, 15, 20, 25 minutes later x width 0.5, 0.75, 1, 1.25.
2. **Which days.** z = yesterday's 16:00-to-16:00 move / the noise at 16:00. Full size if z > -1, half if -1.5 < z <= -1, no trade below.
3. **Fade.** If z < -1.5 and today opens below yesterday's close: hold the opposite of the band position.
4. **Night.** Long from 16:00 to 09:30. Size = share of the last 15, 30, 60 and 120 minutes that closed down. No night across a half session.
5. **Opening range.** First five-minute bar with a body of at least 25% of its range: trade its direction at 09:35, stop at its other end, out 16:00.
6. **Weights, each January.** Mean / variance of each piece over all earlier years, negative = 0. Band and opening-range pieces add to 1x, nights add to 1x, the fades share 1x.
   ES opening range got 0 every year. NQ is about 46% band, 17% opening range; ES band 37%; nights half and half.
- Costs a side: one tick + $0.62 a contract (NQ 0.56 points, ES 0.374). The contract change is taken out as carry only (`roll.py`).

## Rolling chain (weights from earlier years)
| | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 | a year | Sharpe | worst fall |
|---|---|---|---|---|---|---|---|---|---|---|
| Book, $100k, whole contracts, to 11 Dec | +59.0 | +18.1 | +31.4 | +9.3 | +29.8 | +18.1 | +11.0 | 24.6 | 2.14 | -10.5 |
| Day half | +18.2 | +9.5 | +37.0 | +7.1 | +14.6 | +12.3 | +0.3 | 13.8 | 1.89 | -5.2 |
| Night half | +33.1 | +8.3 | -5.9 | +3.7 | +12.6 | +2.2 | +13.6 | 9.2 | 1.07 | -14.9 |

Without its best year (2020): 20.4% a year, Sharpe 1.96. At 2x costs: 21.6%, Sharpe 1.90 (2023-26: 14.9%, 1.58). At 2x leverage: 53% a year, worst fall -21%, typical shuffled fall -17%, chance of losing half about 0. Leverage is not an edge.

## What improved round 16's rule
| Net Sharpe | 2017-22 (built on) | 2023-26 (kept shut) |
|---|---|---|
| NQ band, every day | 1.09 | 0.70 |
| NQ band, not after a big fall | 1.68 | 1.43 |
| ES band, every day | 0.28 | 0.12 |
| ES band, not after a big fall | 1.04 | 0.86 |
| NQ night after late selling | 1.01 | 1.35 |
| ES night after late selling | 0.81 | 1.01 |
- After a fall of more than 2 noise units the band rule loses 12 to 16 basis points a day on both markets, in both periods (236 NQ days; Sharpe -1.0 to -1.6). That is the finding of this lab.
- Round 16's 10:00 / 10:30 clock was the best of six start times (NQ 0.99, average 0.70). Averaging removes that luck.
- **Must it earn on few days? Yes.** Any profit target from 1.5 to 3 noise units cuts NQ from 1.56 to 0.40-0.85. The book no longer depends on ten days: 9.25 bp a day, 7.13 without the best 10, 2.88 without the best 50.

## Luck checks (1,000 twins each, 2023-26)
- Day filter against random skipped days of the same volatility: 0 of 1,000 as good, on NQ and on ES.
- Band against another day's position path: NQ 0 of 1,000, ES 9. Night against random nights: NQ 14, ES 45. Always long at night: Sharpe 0.80 and 0.57, nights without late selling about 0.
- Buy and hold NQ futures: Sharpe 0.68 since 2020, 0.99 since 2023. Correlation with the band -0.09, with the night +0.46.
- Truncation proof: 60 of 60 positions unchanged when everything after the check is replaced by noise.
- Fresh sessions 14-22 December 2026: +4.6% in seven days. Too few to prove anything.
- Trials: 787 looks (`trials.csv`): 691 on 2017-22, 96 after the freeze (the opening itself, the chains and the sensitivity tables). No setting was changed after 2023-26 was opened. One repair was made after it: real weekend gaps in contract-change weeks are now charged (Sharpe 2.21 to 2.20).

## What could break it
- **The band does not travel.** On the Russell 2000 and the Dow (never read before) it earns nothing: Sharpe -0.61 and -0.20 on all days, -0.19 and 0.04 with the day filter. The filter, the fade and the night helped there too (night 1.08 and 0.65). With all four markets in the chain: 22.0% a year, Sharpe 2.02.
- The band was already known to be positive in 2023-26 (round 16). Only the day filter, fade, night and averaging were blind there.
- **2026 was thin by day:** the day half made +0.3%.
- **Late orders cost:** 5 minutes late Sharpe 2.04, 10 minutes 1.84, 15 minutes 1.64 (2023-26: 1.75, 1.58, 1.29). Free futures quotes run about 10 to 15 minutes behind.
- The night half is a long-stock bet with gap risk: -14.9% worst fall on its own, lost 5.9% in 2022. MNQ and MES exist only since May 2019; before that the prices are the big contract's.
- Fades and very large falls: 145 NQ days in ten years.

## Sameness
Different from all 216 files of rounds 19 to 21. Closest: discount snapback 0.35 a day, 0.10 a week; weekend snapback 0.31 a day.

## Feeding it
LSE Data (free key already in the app) stores NQ and ES minutes the morning after, as the LIT NQ paper account uses: a paper account can be judged each evening at the true prices. For live orders it needs undelayed five-minute bars with volume; a free source for that was not checked.

## Dead
- One ridge on 25 intraday facts, trained on earlier years: NQ 0.44, ES -0.27. NQ/ES ratio band: gross 0.8, net -0.4 to -1.2. ES opening range: -0.15, then -1.05. Take profits, checks every 5 or 10 minutes, breakouts of yesterday's range (NQ 0.09), ES agreement as a filter (0.96 to 0.89): no gain.
- Sizing by 1/VIX: 2.41 against 2.20 for the chain, but 1.98 against 1.87 on 2023-26 and the January procedure did not keep it. No day trades on Fed days: no gain on 2023-26.

## Files
`system.py` (pieces, January weights), `nb.py` (band), `roll.py`, `lib.py`, `chain.py`, `book.py` (whole contracts, truncation proof), `luck.py`, `sens.py`, `late.py`, `fresh.py`; frozen originals `system_v1.py`, `nb_v1.py`, hashes in `data/freeze.sha256`.
Rebuild from the project root, through `scripts/heavy.py`, inside this folder: `fetch.py`, `lib.py NQ ES RTY DOW`, `chain.py`, `book.py`, `fresh.py`. Returns: `returns_nasdaq_day_book.csv`; its halves `part_day.csv`, `part_night.csv`.
