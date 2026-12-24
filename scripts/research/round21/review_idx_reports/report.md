# Review of idx_reports: Report Vote Book (round 21, 2026-12-24)

**Verdict: HOLDS, as a MOONSHOT.** My own rebuild from the raw report facts earns 24.8% a year, Sharpe 1.38, worst fall 27.5% (2023 to 21 Dec 2026).
With the lab's scores in my rules and account it is 19.6%, Sharpe 1.19, fall 26.3%, against 19.3%, 1.18 and 21.3% claimed.
Expect about 17% to 25% on this history. It still hangs on two stocks, and luck reaches further than the lab said.

| | A year | Sharpe | Fall | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| Lab's claim | 19.3% | 1.18 | 21.3% | +15 | +6 | +74 | -7 |
| Full rebuild (own 51 report and 12 price facts, scores, rules, account) | 24.8% | 1.38 | 27.5% | +17 | +12 | +75 | +5 |
| Lab's scores in my engine | 19.6% | 1.19 | 26.3% | +16 | +7 | +75 | -7 |
| Rebuild, 2x costs | 22.2% | 1.26 | 29.1% | +15 | +10 | +72 | +3 |
| Rebuild, one session later | 19.8% | 1.16 | 27.2% | +16 | +8 | +56 | +5 |
| Six random halves of the report facts | 16.8 to 24.8% | 1.10 to 1.65 | 15 to 29% | | | | |
| Price and filing facts only | 15.4% | 1.29 | 20.5% | +20 | +7 | +36 | +1 |
| Every report passes, random order | 10.7% | 0.86 | 24.9% | -3 | +9 | +65 | -14 |

Daily correlation with the lab's file: 0.97 with its scores, 0.91 for the full rebuild.

## Why the numbers differ
- **Facts.** The rules name "about 48 facts" without defining them, so I chose my own. Score correlation with the lab: 0.93 and 0.95. That choice moves the result by several points a year.
- **"ens" score.** I use the plain mean of the two percentiles, as described. The lab ranks that mean again. I did the same when using its scores.
- Reports (7,340 of 7,362 shared), upload times, 40-session returns (0.999) and profit growth (1.000) agree.

## Tried to break it
- **Future data: none found.** Every report is used after its file went up, and no file came before its exchange notice. Quarter figures use the earlier report only when it was
  already up. Labels end before each January. Cutting the data at 2025-06-30 changes no score. The next-day gap and first-day return sit in the lab's fact table but not in its scores.
- **Costs, lots, 5% of volume, limit locks:** charged. Rp 1 bn 25.1%, Rp 5 bn 24.7%.
- **Two stocks.** WIFI (+840%) and JARR (+739%) are the result: without WIFI 16.5%, without JARR 17.2%, without WIFI, JARR, PANI and WIIM 6.4%. Without 2025: 11.5% (lab's version 4.5%).
- **Luck reaches further than reported.** 41 runs with scores dealt to other companies of the same week, rules chosen again each time: mean 8.5%, best 21.8%. One of 41 reached 19.3%,
  two of 41 reached Sharpe 1.18. The lab's "average 3.6%, best 8.3%" keeps the rules fixed. Its own fair version (mean 8.6%, best 14.7%) had only 10 draws.
- **Score.** Rank correlation with the next 40 sessions: 0.19, 0.09, 0.02 and 0.23 for 2023 to 2026. In 2025, the year that made the money, it ranked nothing; the 25% trailing stop and the
  long hold on two runners did.
- **The lab's benchmark uses the future.** Its average liquid stock picks each day's list with that same day's turnover, so stocks that jump join on the day they jump. I get 10.4% a year that
  way (lab 10.8%), -3.9% with the list of the evening before, and -0.1% bought and held for 20 sessions. The book is therefore better against the market than the lab says: beta 0.46, alpha 24.7%
  a year, t 3.4 for my rebuild. "The average report loses 3.7%" is too gloomy for the same reason. The trades are not affected, because labels are ranked inside a week.
- **Dead companies.** Names the exchange's list no longer holds were 0.3% to 0.5% of liquid stock-days from 2023 (1.9% in 2021), so the flattery in the tested years is small.
  Liquid stocks without a readable report: 6.4% in 2023, 1.1% in 2026; they did 0 to 8 points worse over the next 40 sessions.
- **Price bars.** No zero opens and no open outside the day's range. All of the 40% day moves I looked at on the busiest day were illiquid Rp 1 and Rp 2 stocks.

## If it goes on paper
- **One stock can grow to 42% of the account** (JARR), 31% for WIFI. The rule has no limit. With no stock above 10%, my rebuild makes 22.6%, Sharpe 1.64, fall 12.4%; with 5%, 17.7%, fall 12.1%.
  I tried four limits after seeing the result, so take this as risk control, not as extra return.
- The family was designed after 2023 to 2026 had been seen, as the lab says. Nothing here cures that; only paper trading does.
- It needs the daily fetcher that is not written yet.

## NOT_CHECKED
- The XBRL files against idx.id itself: my single request for its robots.txt came back empty, so I stopped there. I used the lab's downloaded facts.
- Whether an upload replaced an earlier file whose numbers differed. Dropping the reports with two uploads in the list: 24.4%.
- Prices of WIFI and JARR against a second source.

Code: `events.py` (facts), `rb.py` (scores, rules, account), `tests.py` (break tests), `bars.py`, `jump.py`. Returns: `returns_rebuilt_report_vote_book.csv`. Logs in `data/`.
