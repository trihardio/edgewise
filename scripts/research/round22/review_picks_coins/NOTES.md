# Review of picks_coins (Coin Pick Book)
- 24 Dec 17:25: folder did not exist when attempt 4 began. Nothing of attempts 1 to 3 was left, so this starts from zero.
- Raw inputs: round16/p2_data/binance (1h bars, funding), round19/ml_crypto/data/dec_h + dec_f (1 to 21 Dec), round11_positioning/binance_daily (open interest, long/short)
  and flow_v2/metrics (from Oct 2026), round21/review_vetoes/data/flags.pkl (borrow and unlock list made by round 21's reviewer).
- Steps: prep.py (hourly store + daily panel), facts.py (36 facts), pick.py (yearly choice, 16 books), book.py (trades by the hour), then compare with the lab.
- 17:45: prep.py done (682 coins, 14.9M hours). facts.py + fwd.py queued. pick.py (choice, 16 books, account) and base.py (main result) written, not run yet. Lab's strategy code not opened yet (only its input paths and the first 50 lines of b1_panel.py, to find the raw December bars).
- 18:10: rebuild code frozen (hashes in frozen.sha) while still in the queue; only now opened the lab's code. go.sh facts.py fwd.py base.py also runs attack.py at the end; logs in data/*.log.
- 18:22: before the first run: start day of the account corrected to 31 December 2021, and an option `net=True` added to pick.run after reading the lab's f1_book.py (the lab nets a coin's time exit against its new entry; the claim text says it only in the code).
  Lab code read: no use of future data seen so far. Points to test: trade shape set on the hand-made score of the same years (shape.py), 17 of the 36 facts come from Flow Book v2.
- 18:27 FIRST RESULT (data/base.py.log): my rebuild 39.5% a year, Sharpe 1.63, fall 18.1 when a time exit is netted against a new entry of the same coin (as the lab does); 26.5 / 1.18 / 22.1 without netting. Lab 35.4 / 1.50 / 22.4. Daily correlation 0.978.
  2x costs: 21.3 netted, -0.3 not netted. Best 10 coins out: 14.3 (not netted). Twins: mean -20, best -8. attack.py.log has the rest, shape.py.log the 27 trade shapes. Next: entry hours, facts menu without Flow Book's own facts, look at the biggest trades.
- 18:40: 27 trade shapes (shape.py): average 37.3% a year, Sharpe 1.59; shape picked on earlier years only 48.6 / 1.71. The shape is not hindsight. Queued: go2.sh = last.py (netted attacks, menus) + five fill hours (data/hours.log); same.py on the claim.
- 18:45: last.py.log done. Netted: a day late 38.9, three days late 34.3, best 10 coins out 25.8, over $10M a day only 33.8, 3x costs 5.5, 30 twins best -2.3, dead coins give no profit. Menu without taker and buying/open interest: 10.9 / Sharpe 0.63 (the money is the flow facts). Waiting: fill hours, same.py; then report.md and the verdict (heading for HOLDS).
- DONE: report.md written, verdict HOLDS. gap.py: the lab's score in my account 31.6 against 32.4, corr 0.998.
