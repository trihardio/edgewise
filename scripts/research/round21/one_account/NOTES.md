# one_account lab, running notes
- x0_hourly.py: hourly memmaps data/h_*.npy (delete when done, 1 GB) and data/g4.npz (4-hour step returns, funding).
- x1_flow.py: T_*.parquet = targets (row d traded at the 00:00 open of d+1) of Flow v2, Flow Machine, ML Book, Winner Picker. All equal the saved returns.
- x2_sparse.py <book>: E_*.parquet = trades (ts, sym, dw = share of the book's equity, rate) and R_*.csv = returns, for lean, team, bounce, listing, unlock, venue, rotation, rotation_trend.
- x3_miner.py: T_miner = the reviewer's corrected Miner All.
- Own cost a year of each book (2022-26, % of its account): flow v2 4.1, machine 5.2, ML 4.0, picker 3.8, lean 6.1, team 3.3, bounce 3.1, listing 6.6, rotation 8.7, rotation+trend 10.2.
- 07:45 First run of c1 had a SIGN ERROR (the rest not yet traded was added, not subtracted): bands looked like +9%/yr. Fixed; every band figure before 07:45 is void.
- Netting alone, 11 perp books, equal money: cost 4.02%/yr of the account, 0.84%/yr of it cancels.
- IDX trade lists done: I_*.parquet (x5_idx.py), US: U_*.parquet (x6_us.py). i1_net.py = IDX account. c2_books.py = which books earn their place, rolling choice.
- 07:47 Crypto results (11 perp books, equal money, 2022-26): separate 24.7%/yr (Sharpe 3.20), cost 4.02%/yr. Netting +0.67%/yr. Netting + resting orders (4h, then market) +1.50%/yr, positive every year (+1.8 +1.7 +1.4 +1.4 +1.1). Bands: +0.1 to +0.3 on top, not in 2025. Slower or later trading loses 4 to 9%/yr.
  Why (d1_slip.py): the loss is a handful of stop-outs of shorts (BLESS +209% in 4 h on 2025-10-15, MMT, TUT) that were made to wait. The daily books' own trades earn about nothing in the next 24 h. So: stops at once, daily trades may wait. engine.shared2 tests that.
- IDX (9 books, 2019-26): separate 39.6%/yr, cost 7.8%/yr of the account; only 2.4% of trading cancels; netting saves +0.18%/yr. Resting orders LOSE 2.2%/yr. Waiting with sales: noise (Sharpe down).
- 07:52 US: netting engines A/B and the three closed-end fund books saves 0.03%/yr. Nothing.
- 07:52 IDX: ticks are 5.6 of the 7.8%/yr cost. Refusing purchases with a tick over 1.1%: mixed by year, no better than random refusals by much. Dead.
- 07:53 Crypto rolling (way of trading chosen each January from 18 ways, stops never wait): +1.06%/yr over separate accounts, t 3.7, by year +1.7 +0.9 +1.5 +0.1 (2023-26). Equal-risk weights: +0.26, t 0.5. Dropping books by past Sharpe lowers the Sharpe (3.56 to 3.40): keep all.
- Next: c3_final.py (fixed rule, harder fills, resting in separate accounts, random hours, margin, rotation on perps), then report.
- 08:02 Found: the rebuilt trade list of Listing Short 2 put every stop-out at noon at the day's close, after the pump. Fixed (real exit hour, stop price); every crypto number is run again after this line.
- Resting orders: gain +0.8%/yr on top of netting with a 5 bp trade-through; with 20 bp it turns into a loss. Netting itself needs no assumption.
- 08:58 DONE. Final coin numbers use the round's cost rule (memecoins 1% slippage): d4_meme.py. report.md written. Hourly memmaps deleted; x0_hourly.py makes them again (needed only by x2_sparse.py venue).
