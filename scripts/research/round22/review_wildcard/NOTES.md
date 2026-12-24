# Review of lab wildcard, working notes (attempt 7 started 24 December 22:41)
- Attempt 6 rebuilt both rules before opening the lab's code. Results are in data/c1.log to c5.log. c6_gaps.py crashed (empty frame with object columns) before it saved any file.
- Claim 1, own rebuild (fill at the open right after the reading): +40.2%, Sharpe 2.76, fall 5.1%; correlation with the lab file 0.988. With the lab's fill one hour later: +36.1%, 2.47, 4.7%, correlation 0.996.
- Claim 2, own rebuild (hourly Bitcoin beta): +18.8%, Sharpe 3.15, fall 3.1%; correlation only 0.82. The lab uses a daily beta (21:00 to 21:00).
- Marked every hour, claim 1 falls 6.7% (lab says 4.8% from weekend totals).
- To do: fix c6, split repair, average-price fills, delisted names, live code check, count of trials, report.md.
- 22:55 c6 fixed and run (data/c6.log). Claim 1 with the lab's fill (one hour later) and 14-day volume: +35.1%, Sharpe 2.43, fall 4.9%, correlation 0.996 (lab +35.6%, 2.39, 4.8%). Paper exits in the same simulator +32.2%, 1.80.
  Claim 2 with the lab's daily beta: +23.0%, 3.72, 1.6%, correlation 0.94 (lab +22.1%, 3.42, 2.0%). With an hourly beta +18.8%, 3.15, 3.1%. Rebuilt daily returns saved.
- Next: c7_more.py (average-price fills, jumps, delisted names, exposure, halves, MEXC, lab volume rule in claim 2), then report.md.
- 23:05 c7 run (data/c7.log). Average-price fills change nothing (claim 1 +36.0%, 2.51; claim 2 +21.3%, 3.76). No price jump over 10% inside a trade of claim 1. With the lab's volume rule claim 2 is +21.7%, 3.45, 2.2%, correlation 0.985, 667 trades (lab 672).
  MEXC repeats the exit change in my own code: 2.21 to 2.98 (fill one hour later), equal swings t 2.4. Claim 2 simple form marked every hour falls 3.1%.
- Live code read (src/lemma/forwardtest/weekend_snapback.py): 4-day volume and entry right after the reading, as in my rebuild, not as in the lab's simulator. EXITS is the only constant that has to change; tests/test_weekend_snapback.py line 93 names the old hours.
- Next: c8_missing.py (delisted names; run it through heavy.py), then report.md.
