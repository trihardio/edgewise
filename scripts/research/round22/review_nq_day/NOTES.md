# review_nq_day notes
- Attempt 3 started 24 Dec. The folder did not exist: nothing from attempts 1-2 was on disk. Everything here is new.
- prep.py/grid.py/rebuild.py = my own rebuild from the written rule, BEFORE opening the lab's code. Contract changes happen at 18:00 New York (Mon of expiry week to 2021, Tue/Wed later);
  I remove the jump measured against the cash index (week_daily.parquet).
- Result (fractional contracts, 2020 to 22 Dec 2026): 26.2% a year, Sharpe 2.22, worst fall -10.2%; 2023-26 18.7% / 1.90. Lab 25.5 (252-day year) / 2.19 / -10.5. Daily correlation day half 0.989, night half 0.993.
- Next: attack.py (halts of March 2020, late fills, best days, whole contracts from different start years, parameters, beta), then read lab code, trials, freeze.
- cmp.py: piece by piece the lab's code and mine agree (corr 0.97-1.00). 2x cost gap explained: lab keeps the 1x weights (21.9), mine re-weighted (24.8); on equal terms mine is 22.2.
- attack2.py: late fills, parameters, thresholds: nothing breaks it (Sharpe 1.8-2.4); z -0.5/-1 is worst (1.95, dd -17). attack1.py: halt days of March 2020 were losers, not winners.
- Open: exact contract-change dates (lab uses Monday for Jun/Sep 2022, LSE changed on Tuesday).
- roll_check.py: my change dates match the 18:00 gaps; lab misdates Jun and Sep 2022 (Monday instead of Tuesday) and removes 15-25 bp too little per quarter (bill rate less dividends is below the true futures financing). Effect about 0.2% a year.
- same.py: "different" confirmed (0.35 daily highest).
- Freeze: hashes of nb_v1.py/system_v1.py match data/freeze.sha256 (15:19), chain.py first written 15:22; all x*.py read only to 2022. The 2023-26 files were on disk since 15:07, so the blind claim rests on the scripts, not on a lock.
- Running: attack3.py (whole contracts by start year, luck, 2x+late, CSV statistics) -> attack3.log and returns_nasdaq_day_book.csv; other.py (RTY, DOW). Then report.md and hand in.
- DONE: verdict HOLDS, report.md written. One minute late everywhere: 24.1% / 2.09 (minute.py).
