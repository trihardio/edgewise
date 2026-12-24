# Review of Crowd Clock (round 21, lab etf_flows, 2026-12-24)

**Verdict: HOLDS, with three facts in the claim to correct.** Built from the description and the raw ProShares file with my own code, 2011 to 18 December 2026:
**16.7% a year, Sharpe 1.02 over T-bills, worst drawdown 25.7%.** The lab's returns file gives 16.6%, 1.01 and 25.3%. The two daily files correlate 0.9994.
Return beyond QQQ and SPY: 6.2% a year, t 2.5. Expect less than that: see "How firm".

## Correct these before it goes on paper
1. **The Sharpe of 1.12 does not subtract cash.** Over T-bills it is 1.01 (the lab's own `clock2.txt` prints it as exSh 1.01). The market's 0.92 has the same fault: it is 0.82. The gap stays 0.2.
2. **There are 1,536 versions, not 768, and the proof holds the best 153, not 76.** `clockW.pkl` has 1,536 columns. Built as the claim is written (best 76), it makes 15.5%, Sharpe 0.98, t 2.4.
   The trial count of the lab was not checked again.
3. **`live.py` does not trade the proven rule.** It keeps the 45 index-fund versions out of a best-76 list. Rolled through the years that way: 15.0%, Sharpe 0.99, drawdown 19.9%, t 2.4.
   Simple repair: offer only the index, Nasdaq and S&P fund groups (1,152 versions) and hold the best 115. That made 16.5%, Sharpe 1.01, drawdown 25.2%, t 2.4, and needs no sector or country fund.

Small: the claim's years are dated by the evening of the signal, its CSV by the day of the fill. That is why 2020 and 2021 read 48.2 and 8.6 in the claim and 51.4 and 5.9 in the file.

## By year (mine, dated by the fill)
| | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Clock | 4.7 | 21.2 | 17.0 | 20.5 | 5.5 | 9.2 | 7.8 | 4.5 | 49.7 | 51.1 | 5.7 | -18.4 | 59.9 | 17.2 | 17.4 | 18.5 |
| Its own QQQ/SPY mix held, same swings | 3.6 | 13.7 | 23.3 | 14.3 | 4.3 | 8.4 | 22.4 | -1.6 | 30.6 | 31.5 | 20.3 | -22.1 | 35.4 | 21.6 | 16.8 | 8.7 |

The held mix made 13.6% a year, Sharpe 0.83, drawdown 26.6%. The clock beat it in 12 of 16 years.

## What I tried to break
- **Future data:** none found. The count of day D is used from the open of D+1. One or two days later changes nothing (16.5%, 16.7%); five days later 14.5%, t 1.6.
- **Revisions:** none. Flows from the archive copies of November 2021, March 2023 and June 2023 equal today's to the last digit on up to 4,273 days, and each copy already held the last closed trading day.
- **Missing days:** the file lacks 21 June 2022 and 2 October 2023. My first run went to cash for n days after each and made 14.0% (with the best 76); a live job must skip such a day, not stop.
- **Costs:** 16.1% at double costs. Tax on dividends is not charged by the lab or by me.
- **Only market exposure?** Measured against QQQ and SPY separately, not the lab's half-and-half: still 6.2%, t 2.5. Weight 0.51 on QQQ.
- **Price or calm markets in disguise?** The same machine driven by price dips, price trend or calm days makes -2.5%, 0.6% and 3.2% beyond the market. With all three taken out the clock keeps 5.2%, t 2.9.
- **Direction chosen afterwards?** I offered the same versions turned round as well (follow the crowd). Every January chose only the fading ones. 17.5%, t 2.5.
- **Luck:** 150 slides of all 1,536 paths with the yearly choice repeated: none beat it on return beyond the market, t or Sharpe (95% of slides stay under 0.7%).
- **2x version with real TQQQ and UPRO:** 29.6%, Sharpe 0.99 over T-bills, drawdown 46.1%; 1.5x 24.1% and 36.8%. Matches the lab. 2022 lost 39%.
- **Sameness:** different; closest is round 19 Engine A, 0.36 daily and 0.49 weekly.

## How firm
The lab's settings sit at the top of their neighbours. Return beyond the market a year when one setting changes and the yearly choice is repeated:

| Change | Beyond market | t |
|---|---|---|
| As claimed (500 days; spans 5, 10, 20, 40; limits 0.25, 0.5, 1) | 6.2 | 2.5 |
| 120 / 250 / 750 / 1,000 / 2,500 days | 5.1 / 3.8 / 5.0 / 3.8 / 3.9 | 2.1 / 1.6 / 2.4 / 1.9 / 2.2 |
| Spans 3, 15, 30, 60 | 3.0 | 1.4 |
| Limits 0, 0.75, 1.5 | 4.0 | 1.7 |
| No choice at all, every version averaged | 3.8 | 2.3 |
| Single best version | 2.8 | 1.4 |

All are positive, so the effect is not one lucky setting, but **about 4% a year beyond the market is the fair number to plan on, not 6%**. 2019, 2020 and 2023 give most of it; the best 6 months of 192 carry 53%.
It lost 7% to the market in both 2017 and 2021. Without 2023: 14.3% a year; without 2023 and 2020: 12.0%. From 2020 alone t is 1.7.

## Today
After the count of 21 December 2026 the 153 picks for 2027 say 8% QQQ and no SPY; the rest sits in bills.

## Not checked
The 95 "leaving" spells, the 56.8% win rate, the other dead ideas of the lab, its trial count, funds closed before 2021 beyond the lab's word, and prices from a second source (both of us use the same Yahoo opens).

Code: `rebuild.py` (rule), `main.py` (numbers), `recon.py` (gap to the lab), `attack.py`, `luck.py`, `extra.py` (revisions, 2x), `livesub.py`, `today.py`. Printouts in `data/`. Daily returns: `returns_crowd_clock_rebuilt.csv`.
