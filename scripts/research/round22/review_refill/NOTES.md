# Review: which returns are a mean of refilled pots? (started 25 December 2026, 01:19)
Task: find every claimed series whose daily return is the mean of separate pots (each pot refilled to equal size every night) and rebuild it as one account.
Method: one account holds the sum of all versions' positions; a lot is sized once, on the account of its entry day, and its later profit is money, not a return of its pot.
Files: common.py (figures), crash_net.py, coin_pick.py. Outputs in data/*.txt. Corrected series: returns_<book>_one_account.csv.
Order: Crash Net, Coin Pick Book, then the rest of survivors.json, then the round 21 portfolio's books.
- Lead, while I worked: the Crash Net on paper is the 12-version form, so that one comes first (its builder: 27.9% a year, 2.66, 5.6 with a freed place one bar later; card 29.2 / 2.60 / 5.4);
  the 384 only if cheap. Coin Pick Book's 2026 was replayed through the live code as one account (+51.9% against the lab's +49.1%, daily correlation 0.9995): check 2022 to 2025 only, do not redo 2026.
  Corrected Venue Fade: ../returns_venue_fade_one_account.csv.
- 01:22 Crash Net DONE (data/crash_net.txt): fine. Twelve on paper with a freed place one bar later: mean of pots 27.9 / 2.66 / 5.6, one account 27.8 / 2.66 / 5.6 (my own run gives the builder's figures).
  Without the bar 29.2 / 2.60 / 5.4 and 29.2 / 2.59 / 5.4. 384: 27.4 / 2.64 / 5.2 stays (largest day moves 0.2 points). Lots live at most a day, so no pot is ever nearly empty.
  Files: returns_crash_net_twelve_as_live_one_account.csv (the paper form), returns_crash_net_twelve_one_account.csv, returns_crash_net_384_one_account.csv, returns_crash_net_384_reviewer_one_account.csv.
- By reading: Lean All Exchanges, Both lean accounts, Crowd Fade (review_coin_books_2/lib.py account(): held positions of the summed weights, every resize charged) are one account. Gate Crowd (review_crypto_new/eng.py
  sim(drift=True): summed weights, the daily resize back to the wished weight is charged) is one account.
- 01:26 **READY: returns_coin_pick_book_one_account.csv.** Coin Pick Book DONE (data/coin_pick.txt, coin_pick.py): fine, and a little better in one account. My account gives the lab's single pots again (gap under 1e-4 in three of three).
  2022 to 2025: delivered 31.9% / 1.45 / 22.4; one account without cancelling 31.9 / 1.45 / 22.4; one account in which opposite trades of the 16 versions cancel, as live, 34.2 / 1.54 / 21.7
  (years 5.9, 25.1, 45.9, 67.9 against 4.7, 23.1, 43.3, 64.1). At 2x costs 18.7 against 14.7. File = these days of 2022-25 plus the DELIVERED days of 2026 (not redone): 37.3 / 1.56 / 21.7 against 35.4 / 1.50 / 22.4.
- By reading, one account and fine: Nasdaq Day Book (positions of all pieces added, sized each day, flat or one night), Strongest Few (ndx_rotation/book.py trade(): summed lists, resize charged),
  Weekend Snapback and Snapback 2 (sized once a weekend, flat after it), Vote Book sooner and Neural Three on five weekdays (vb.py account()), After a Scare, Year-High Leaders and Opening Range Break v4
  (the middle one of five real accounts), Opening and Overnight Auction Pairs (flat every day, one version), Echo Book, Report Day (flat every day), Notice Night, Thrown Out, Flow Book v2 (rv.simulate keeps the drift and charges it).
- Pots averaged, to measure: New Three (15 accounts), Filing Drift fresh and round 21's fast hedged (5), Overlooked Results (5), Report Week (20), Insider evening (12).
- Resized for free, to measure: Big Money Lean of round 20 and its version with the list (round20/review_insider_crypto/r2_lean.py pnl() charges only changes of the wanted weight), Commodity Mix and China ranks (lab's run()).
- 01:28 Measured, all small (data/*.txt; a year / Sharpe / worst fall, delivered then one account): Filing Drift fresh hedged 29.9 / 2.46 / 7.8, 30.1 / 2.48 / 8.0 (as on paper 26.1, 25.7); Report Week 11.0, 11.1; Insider evening 14.6, 14.6;
  Overlooked Results hedged 10.8, 11.0; New Three 16.3, 16.4 (pots evened out only each January); Big Money Lean with the list 53.3 / 1.97 / 17.0, 51.6 / 1.92 / 17.1; Engine A 26.6, 26.3 (paid daily) or 26.7 (shares held);
  Commodity Mix 5.3, 5.2; China ranks 4.5, 4.4.
- Left: TruEV (fixed dollars), a screen of the coin-short books of rounds 19 to 21 for pots that empty (the Venue Fade fault), report.md.
- 01:30 TruEV's file is profit over a fixed $1,000: chained 205%, one account 116% in seven months. Round 21 accounts: books evened out daily for free; paid monthly 49.2 / 67.4 / 80.5 against 49.0 / 67.8 / 81.3 (accounts.py).
- DONE: report.md. Not opened: closed-end fund book, Small-Coin Carry (screen.py). Not rebuilt: round 21's own Filing Drift file.
