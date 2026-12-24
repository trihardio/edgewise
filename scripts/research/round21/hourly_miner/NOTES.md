# hourly_miner notes
- Prior: round 17 lab intraday, R-A: fast taker flow ranks coins well (gross Sharpe 3.0-3.6) but cost eats all of it. New here: blind search, averaging, netting in one account with a no-trade band, new hourly facts.
- `build.py daily`, `build.py 2020..2026` make data/c<year>. `edge.py` = average move against the round trip. `score.py`, `pick.py`, `acct.py` = search, yearly picking, account.
- Data: round 16 hourly perps (dead coins kept), its funding; premium and spot from data/cache/binance_vision; December 1-21 from round 19 (never read by the search).

- 08:35: one bag of 2,000 'all' formulas as one account: Sharpe 1.1-1.3 after cost, +18 to +23% a year, every year positive, turnover 0.17-0.25 a day (slow!). 'new' (no flow/funding/premium) Sharpe -0.2 median: weak. Wide bands best. Next: more bags, neutral bag 'neu', shuffled bag, final.py.
- 09:12: check.py: facts, members and weights do not change when the future is removed (2 cells of the 'disp' state differ by rounding); the C account equals a Python loop.
- neu4 (every fact, neutral to slow taker share, funding, premium): median Sharpe -0.27 after cost, best 0.48, 2022 -12%. The part daily bars cannot see does not pay for itself. Its gross is strong, so next: use it only to choose the hour of trades a slow book makes anyway (pickf.py, over.py).
- 09:25: two bags averaged (all12): rolling 2022-Nov 2026 +25.3% a year, Sharpe 1.46, fall 15.5%, 2x cost +13.9%; December 1-21 -7.0%; weekly correlation 0.61 with round 20's Miner All, left over 4.8% a year (t 0.8). Shuffled bag: median Sharpe -0.06, best 0.33. One bag alone: 1.19.
- Fast score as a clock on a Flow stand-in: kappa .25 lifts Sharpe 1.44 to 1.57 (fast_all_1), 1.44 to 1.45 (neutral fast). First Miner All overlay run is INVALID (30x gross in January 2022, scaling bug fixed in acct.shape); rerun below.
- 09:46: main version = all four bags averaged (all1256): rolling +24.2% a year, Sharpe 1.43, fall 16.1%, 2x cost +13.0%, without 2026 +17.9%, December -7.6% (spot facts missing in that file). After round 19's four coin books 3.5% a year left (t 0.6). Corrected Miner All of round 20 is +21.5%, Sharpe 1.39 (its review), so this is an equal, not a better, book.
- Overlay (fast score as a clock) on Miner All targets: best plain band Sharpe 1.68, best with the clock 1.63: no gain. DEAD.
- Running: 'wk' bags (hourly facts held 2 to 10 days), seeds 8 and 9, then final.py wk89, mix.py, report.
- 12:35 (attempt 8): six = all four 'all' bags + two 'wk' bags: rolling +28.0%, Sharpe 1.66, fall 18.5%, 2x cost +20.1%, without 2026 +22.9%, December -7.0%, corr 0.69 with Miner All, adds nothing to the five coin books (2.71 to 2.69). Now: check2.py (bag scale without future, single bags, sides, liquidity, slippage), eight = every real bag incl. the losers, then report.
- 12:33: eight = every real bag incl. the two weak ones (least chosen version): +23.5%, Sharpe 1.40, fall 20.4%, 2x +12.5%, without 2026 +19.6%. check2.log and dec2.log running.
- 12:45: DONE. report.md written; December with spot facts -6.8%; answer handed in.
- 12:55: phase.py: four start hours Sharpe 1.66 1.85 1.69 1.65. DONE.
