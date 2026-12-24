# paper_gap notes (round 22)
- Snapshot of all ledgers, 24 Dec 15:05 local (07:05 UTC): `data/snap_1505/`. All numbers are against it.
- `env.py`: imports the live modules, never writes a ledger, one request at a time, answers kept in `data/http/`; caches are copies in `data/cache/`.
- `fetch.py funding|days`, `minutes.py`, `minutes_api.py`: Binance funding since 1 Dec, 140 days, 1-minute bars 22 to 24 Dec.
- Books start on 21 to 24 December: at most 3 days. No profit claim can come from this; faults can.
## Found so far
- Venue Fade: short DIA at 0.1729 (00:06 UTC), test price is the 00:00 open 0.1845. Funding 7.1% of the position in 7 hours is real (hourly stamps, Binance).
- Nine daily weight books (flow_book, trend_book, flow_v2, flow_machine, ml_book, ml_picker, miner_all, big_money_lean, lean_okx): `targets.py` rebuilds
  today's target from kept data, correlation with the ledger 0.997 to 1.000, no coin on the wrong side. `sim.py` rebuilds the money from 1-minute
  bars and Binance funding: within $30 of every ledger. So price, funding sign and cost arithmetic are right.
- Late runs on 23 Dec (0.6 to 7.4 h, bad network, not sleep): moved results by -$18 to +$141. Not the cause of any loss.
- `spread.py`: first days without the opening cost sit at the 11th to 45th percentile of tested runs of the same length. ML Book -0.72%, Winner Picker -0.76%: bad luck.
- Opening the whole book on day one costs 0.13 to 0.15% once; tests start with the book already on.
- Failed Bounce Short: own 4-hour bars and indicator give the same five signals at the same hours. Unlock Short (ONDO), Listing Short (STRN on Bybit): same as own rebuild.
- Shared account: its positions equal the sum of the eleven books to the cent.
- All yearly configs hold 2027.
- Running: `vf/veto.py`, Venue Fade with a rule against extreme funding (the round 19 reviewer asked for it; never tested). Output `vf/data/veto.txt`.
- `batch2.py`: price, funding and cost by day match the ledgers; no 00:00 funding stamp was missed; event entries equal the minute's price. Exception: Flow Book cost
  $30 and $31 against $19 and $15 rebuilt on 23 and 24 Dec. Suspect: `MIN_COINS = 0.95` lets up to 5% of the coins be missing, and a coin without funding leaves the book for a day.
- DIA: at the 00:00 open 0.1845 the short would stand at -$1,356 instead of -$2,117 at 07:00 UTC (paid 0.1729 at 00:06).
- Discount Snapback: order for tonight (sell RVT, buy TYG) rests on a 23 Dec NAV of TYG that repeats the 22nd (42.14) on its ex-dividend day. `funds.py` measures it.
  Real quotes at 10:21 New York on 22 Dec: 0.45% wide on average over the ten funds, 0.21% charged.
- Coin Rotation counts about 105 tokenised US stocks (NVDAB, SOXLB, SPCXB) as coins. `rotation.py` measures it.

## After 16:10 local (24 Dec)
- Venue Fade: skipping or leaving shorts that pay extreme funding makes it worse (rolling 3.2% a year with the variant chosen each January, base 8.9%): the events that
  pay most funding are the best trades (57 events under -2% a day: +9.6% each). No funding limit. DIA's funding is inside the spread. (`vf/veto.py`)
- The price of its shorts falls 0.30% on average in the first 6 minutes after 00:00 (349 events since 2022, t -4.5; 0.41% in 2026), 0.14% in the first minute.
  The live version makes 32.1% a year since 2022 filled at 00:00, 29.4% six minutes late; its 2026 is 20.0 and 16.4. (`vf/fills.py`, `vf/late.py`)
- **Venue Fade trades one version picked each January. The round 19 reviewer called that pick the weak part** (review_events/report.md:20). Average of all 128: 17.9% a
  year, Sharpe 1.63, worst fall 8.9%, against 8.9%, 0.65, 22.5%. Better at all eleven entry hours from -12 to +12. (`vf/avg.py`, `vf/judge.py`)
- Same in Unlock Short (average of 80: 16.0% and 1.19 against 8.2% and 0.66, reviewer) and Crash Net (average of 384: 25.3% and 2.40 against 18.6% and 1.77, reviewer).
  Running: `ul/avg80.py`, `crash_avg.py`, `vf/dec.py`. The other books that hold one pick a year: Listing Short (average no better), Cascade Rebound (all picks the same).
- Discount Snapback: 81 of 247 NAVs of 23 Dec still repeated the 22nd at 08:10 UTC, usual is 36. With the late NAVs in, the rule buys TYG, not AVK, on 21 Dec (9 of 10 right).
  Tonight's swap RVT to TYG stands with the payout taken off. Old NAVs cost: 21.5% a year with all in, 18.7% with a fifth old, 13.8% with 90% old, one session late 17.3%.
  (`funds.py`, `stale_nav.py`)
- Stock accounts: Leaders, Trend State, Rescue, Neural, Vote, Engine A and B, Crowd Clock, Lock-up Fade, Auction Clock decide the same today as in the ledger. (`stocks_replay.py`)
- Not traded and right not to: Crash Net (deepest fall 3.1 v, needs 5), Cascade (-2.5%, needs -9%), Prize Fade (no event since the start), Reopen Fade (PNUT's perp is closed), Calm in Bulls
  (bitcoin 47,040 under its 200-day 68,607), As-One Seller (0.48, needs 0.6), Coin Rotation (gate shut).
- Coin Rotation: if its market check opened today a third of the money would go into tokenised US stocks (NVDAB, SPCXB, SOXLB); 11 of the top 50. (`rotation.py`)
- 16:50: `vf/judge.py`, `vf/placebo.py`, `vf/dec.py`, `crash_avg.py`, `crash_mark.py`, `crash_trades.py`, `ul/avg80.py`, `ban_check.py` done; numbers in `report.md`.
- Jakarta was closed on 24 and 25 December: the six orders of the Vote Book fill on the 28th.
- The live Venue Fade finds an Upbit or Coinbase coin only in its scan on the entry day (`WAIT` 1 day), so selling at 00:00 also needs a scan just before midnight.
- Awake windows, local time: 25 Dec 16:05-17:00 (Friday condor), 25 Dec 20:00 to 26 Dec 04:00 (Vol Regime), 26 Dec 11:00 to 28 Dec 03:00 every hour (Weekend Snapback).
- `data/` is ignored by git and holds a private copy of the ledgers: never move it out of `data/`. The 1 GB panel in `vf/data/*.npy` was deleted; `vf/load.py` rebuilds it.
- Finished. Nothing is running.
