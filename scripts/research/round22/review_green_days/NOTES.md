# review_green_days, notes
- pan.py: panel rebuilt, equals the lab's (only the three Taiwan books differ, and the lab does not use them). Fault: ringgit, Hong Kong and Singapore dollars were never turned into US dollars. data/ecb_*.csv repairs it.
- rb.py: blind build of the three accounts. var.py: same code with the lab's lists of books: 21.4 / 28.1 / 39.3% a year (lab 21.1 / 27.8 / 39.0), daily correlation 0.985 to 0.995. The arithmetic holds.
- beta.py: New Listing Short (round 18) is a bare short, not hedged. Kick-off Short as well. Both stand in the lab's hedged list.
- About a dozen books of units_2027.csv have no paper account (Malaysia, Singapore, Hong Kong, trend-carry, hourly miner, New Listing Short of round 18 and others).
- attack.py <part>: fixed, paper, stress, plan, drift, size, early, random. Output in data/a_<part>.txt.
- Done 24 December: report.md written, corrected and on-paper returns saved.
