# Review of index_options: calm_not_asleep (2026-12-24, second pass, 12:46)

**Verdict: HOLDS, as the MOONSHOT the lab calls it.** A fresh rebuild gives 7.05% a year against the claimed 6.9%. It still earns less than the S&P 500 held at the same swings (7.4%),
and one crash out of a calm market costs about half the account at size 0.5. Small paper account only, size 0.25 at most.

This pass was needed because the lab changed its file at 12:37, after the first review. The change is the fix the first review asked for: dividends now count in the sector prices. The first review's
"corrected" files (`returns_calm_not_asleep_corrected.csv`, `weight_corrected.csv`) are no longer needed.

| 2010 to 22 Dec 2026, size 0.5 | Lab now | Rebuild v2 |
|---|---|---|
| Return a year | 6.9% | 7.05% |
| Sharpe over T-bills | 0.68 | 0.71 |
| Worst fall | 9.7% | 10.6% |
| Since 2019: return, Sharpe | 8.6%, 0.66 | 8.8%, 0.71 |
| At 2x costs / one day later | 6.3% / 6.8% | 6.5% / 6.4% |
| Without 2023 | 5.7% | 5.9% |
| S&P 500 at the same volatility | 7.5%, 0.75 | 7.4%, 0.75 (since 2019: 8.9%, 0.73) |
| Beyond S&P exposure | 3.0%, t 1.7 | 3.2%, t 1.9 |
| Spells, share won, best five's share of profit | 183, 44.3%, 66% | 179, 44.7%, 61% |

Rebuild by year: 2010 9.7, 2011 -2.1, 2012 19.4, 2013 7.4, 2014 1.2, 2015 2.3, 2016 9.7, 2017 7.7, 2018 -3.6, 2019 8.7, 2020 7.0, 2021 8.9, 2022 0.6, 2023 27.5, 2024 5.3, 2025 14.7, 2026 -0.4.
Size 0.25: 4.3% a year, worst fall 5.0%. T-bills paid 1.5%.

## The gap
Daily correlation with the lab's file is 0.988. The lab's weights in my account code give 6.84%, correlation 0.9999, so its account arithmetic is right. All of the gap is in the weights: equal on 83% of days, never
more than 0.2 apart. A 0.1 difference on a jump day explains single years: 11 June 2020 alone is 1.7 points of the 4.5-point gap in 2020. Read single years as good to a few points only.
I did not trace which detail of ranking or selection moves the weights. My futures series matches the lab's at 0.999.

## What I tried to break
- **Future data:** none found. Scrambling signals and futures from 15 July 2019 on changes no earlier weight. Known at close t, traded at close t+1.
- **Publication dates:** Cboe's own releases confirm COR3M on 1 July 2021 and COR1M in the release of 18 July 2022. Sector correlation alone, with no Cboe index: 6.6%, Sharpe 0.65.
- **Settings:** refit on day 8, 15 or 22: 6.8% to 6.9%. Keep the best 0.5% to 25%: 5.3% to 7.1%, with 2% near the top. Selection from 2007-09 or 2008: 6.8%, 7.0%.
- **Luck:** whole choice redone on slid futures returns (200 runs): as good a Sharpe in 0.5% since 2010 and 2.0% since 2019; as good a return in 11.5%. Weights slid in time: 2.0% of 1,000.
- **Only a short-volatility premium?** Always short VIX at the same volatility earned 5.2%, Sharpe 0.48. After S&P and always-short exposure, 3.2% a year is left, t 2.1.
- **Second key:** adds 0.6% to 0.7% a year over VIX alone, t 0.5 to 0.7. The lab's +1.0% to +1.7% looks high. Not proven.
- **Crash:** 30-day VIX futures rose 99% on 5 Feb 2018 in my series (lab: 96%). At full weight: -25% at size 0.25, -50% at 0.5. The highest weight held was 0.9, so such a day can happen.
- **The 2018 escape:** confirmed. Weight went from 0.1 to 0 on 2 Feb, sold at the 5 Feb close, and SVXY fell 83% the next day.
- **Price files:** no zero or negative closes in VIX, COR1M or COR3M; no missing futures day since September 2006; SVXY has at most three flat days in any year.

## Not checked
The lab's dead ideas and SPY option quotes; the S&P plus book mix; sameness was not rerun (first review: different from all 142 files). Raw files were downloaded by the first reviewer at 09:45.
I read the first reviewer's rebuild before writing mine, so the two are not fully blind to each other. The lab's code was opened only after my numbers were out. The idea was chosen after seeing 1992 to 2026; no test here removes that.

## Files
This pass: `rebuild_v2.py`, `tests_v2.py`, `luck_v2.py`, `returns_calm_not_asleep_rebuild_v2.csv`, `data/tests_v2.txt`, `data/luck_v2.txt`. First pass: `rebuild.py`, `tests.py`, `luck.py`, `gap*.py`, `last.py`.
