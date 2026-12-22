# Review of F2 (15-stock IDX monthly book), 2026-12-22

## Verdict: HOLDS WITH CHANGES
- The backtest reproduces from the raw files with separate code. I found no lookahead that explains the return.
- It is not proven. From May 2022 on, leaving out 2025, F2 made 4.0% a year at Sharpe 0.29 (`concentration.json`).
- The profit data adds 15.4 points a year to the year-high rank, 95% interval -0.8 to +32.7. In 2025-26 alone: +8.1, -21.2 to +38.9.
- The project's own v10 did as well at a better Sharpe on the same dates. F2's best use is beside v10, not instead of it.
- Before any paper test: fix the share count, and check what the profit column means in each new table (attack 2).

## My numbers (Rp 100m, 100-share lots, next session's close; `base.json`)
| | 2021-04 to 2024-12 | 2x costs | 2025-01 to 2026-12-11 | 2x costs |
|---|---|---|---|---|
| Return a year | 27.3% | 21.5% | 39.9% | 31.9% |
| Sharpe | 1.34 | 1.09 | 1.45 | 1.21 |
| Drawdown, daily marks | -22.5% | -24.5% | -22.1% | -23.9% |

By year: 2021 +45.0, 2022 +33.3, 2023 +11.2, 2024 +13.6, 2025 +99.0, 2026 -5.2. IHSG 2026: -39.9.
Costs take 4.9% a year in design and 5.9% after.

## Attacks (`attacks.json`, `data.json`; pairs are design / 2025-26 return a year)
1. **When was the profit public? Holds.** 13 of 320 purchases used a report whose upload time is on or after the decision day. The upload
   file also records re-uploads: for 5 of the 6 such purchases since August 2025, the exchange's own table shows a filing day before the
   decision. The sixth, BMTR, stays unclear. Counting a report only after its upload time: 24.7% / 38.9%. Tables one month later (with fix 2): 33.7% / 27.4%.
2. **Broken profit figures. A real fault, small effect on F2.** The lab gets shares from equity / book value. In the 2021-02 and
   2025-04 tables that share count is wrong for every stock; the lab lists neither as bad. Exchange-listed shares instead: 23.8% / 39.3%.
   The two profit ranks alone move from 7.9% to 18.8% in 2025-26 (`compare.json`).
3. **The "surprise" is not one signal.** In 2021 tables 90% or more of new interim figures are the year to date, annualised; later ones are
   12-month sums. Much of the design return comes from that period. With profit added up from the reported figures, from 2022-05:
   4.5% / 28.7%, against 7.7% / 39.9% for the rule as written.
4. **Restated:** 20.4% of statements change by over 5% in a later table. Both codes take the surprise from the first figure seen.
5. **Dollar reporters:** the table is in rupiah. I did not isolate currency effects on the surprise.
6. **Negative profit** ranks low and stays in. 1 purchase had negative equity.
7. **Splits and rights:** 3 adjustments fell inside holdings; the one split matches the share count. Rights worth nothing: 27.0% / 39.9%.
8. **Suspended or delisted:** 41 idle days in 20,208 held days, longest 16 (SMMT). No holding reached 60 idle days, so the exit guess never acted.
9. **Limit locks:** 0 blocked orders with the exchange's limits; 3 buys and 3 sales after 2025 with the lab's looser test. No effect.
10. **Special board:** none of the 15 names held now is on it. Past membership is not in the data, so its call auctions are **not tested**.
11. **Size:** the median order is 0.23% of the day's value, the largest 19.3%. Capped at 5% of a day's value: Rp 1 bn makes 25.2% / 26.4%,
    Rp 5 bn 16.2% / 21.9%. Only stocks trading Rp 5 bn+ a day: 13.5% / 26.6%.
12. **Cheap stocks:** 3.1% of entries were under Rp 100; the Rp 60 floor removes Rp 50 names. Prices of Rp 200+ only: 30.8% / 41.9%.
13. **Next open instead of the close:** 23.2% against 19.3% from 2021-12, and 43.9% in 2025-26. Earlier opens are missing. Before late 2024
    most opens come from Yahoo.
14. **Trading day (`days_random.json`).** Sessions 1 to 20: design 20.3% to 29.8%; 2025-26 18.6% to 60.6%, median 39.8%. Sessions 1 to 9
    use the upload-time filter. Sessions 16 to 20 made 18.6% to 24.7% in 2025-26, so the exact level there is partly luck.

## Against simple alternatives (same dates and universe)
| Return a year (Sharpe) | Design | 2025-26 |
|---|---|---|
| F2 | 27.3% (1.34) | 39.9% (1.45) |
| Year-high rank alone | 5.2% (0.36) | 28.5% (1.06) |
| Two profit ranks alone, share count fixed | 21.0% (1.03) | 18.8% (0.73) |
| Equal weight of the universe | -3.5% (-0.23) | -2.1% (0.07) |
| 200 random books, 95th percentile | 13.4% (0.62) | 12.7% (0.54) |
| v10, Rp 1 bn+ tier | 25.6% (1.51) | 41.8% (1.89) |
| v10, Rp 5 bn+ tier | 9.1% (0.69) | 26.0% (1.37) |

- F2 beats 198 and 200 of the 200 random books on return (`mix.json`). Their turnover is close to F2's.
- Averaged over all 20 trading days, F2 beats the year-high book by 12.5 points a year, interval -1.9 to +28.1.
- Part of the gap is lower turnover: before costs it is 14.9 points in design and 3.5 in 2025-26 (`gross.json`).
- Over all ranked stocks the score sorts next-month returns: rank correlation 0.115, t 6.6; year high alone 0.099, t 4.7 (`power.json`).
- v10 runs on Yahoo prices of currently listed stocks, which may flatter it. Correlation with F2 is 0.39 and 0.14; half and half
  gives Sharpe 1.70 and 2.17.

## Concentration (`concentration.json`; best names are picked with hindsight, so this is harsh)
- Without the best 5 names: 15.1% / 16.7% a year. Without the best 10: 10.5% / 6.2%. SMMT alone is 40% of design profit.
- Without 2025: 19.9% a year, Sharpe 0.95.
- Largest name: SMMT 22.5%, SOCI 17.2%. Largest group: Sinar Mas 23.5%, state firms 25.4%. I assigned groups by hand; not checked.
- At least 82.9% of the profit is outside my groups, so no one conglomerate makes it. Coal and oil reached 66% of the book in design.

## Paper test: yes, small and labelled unpassed
- Returns will not settle it soon. At the measured edge, 80% power needs 43 months against the universe and 368 against the year-high book.
- The fastest evidence is the monthly rank correlation over all ranked stocks (about 265): 10 months at the measured size, 40 if it is half.
- Log each month: the table and the hour it was read, all ranks, a year-high twin, v10, and real against assumed fills.
- Split the book over several trading days to cut the luck of one day. Reject a table whose share count is off or whose dates are not quarter ends.

## How the data was fetched
Plain `urllib` GETs one second apart, sent as `research-client/1.0` (`idx_new/get.py`). A search of the lab's scripts found no browser name, cookie, proxy
or login. `f1_summaries.py` tries a failed day up to 3 times. The lab says it left the PDF list after three 503 answers. I fetched nothing.

## Against the lab's report (read after my numbers were written)
- Design 30.2% (theirs) against 27.3%; 2025-26 42.1% against 39.9%. Daily correlation 0.983 and 0.995 (`vs_lab.json`).
- 2021 is +65.3% against +45.0%. The largest gap is November 2021: they bought TMAS in October (+287%), my book a month later (+96%).
- They call two tables unusable (2021-09, 2025-12). I add 2021-02 and 2025-04; the second sits inside their sealed window.
- They describe the surprise as quarter against the same quarter a year ago. In the 2021 tables it is not.
- Random books, 95th percentile after 2025: 22.6% (theirs) against 12.7%. I did not trace this.
- They left next-open fills and v10 untested; both are above. We agree that F2 is not a pass and that the year high carries much of 2025-26.
