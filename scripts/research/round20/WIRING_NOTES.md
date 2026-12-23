# Round 20 wiring notes (one agent wires seven modules; the lead registers them)

Order since 2026-12-23 21:21 (lead): crash_net, weekend_snapback, idx_vote, small_coin_carry, **quarter_opener** (must be ready before the first IDX session of
January 2027), as_one_seller, miner_all. `reverse_carry` is broken and stays out.
Live dry runs use a scratch ledger folder (`bot.DIR` moved), never `data/portfolio/`.

| Module | State | Test result | Open problem |
|---|---|---|---|
| crash_net | done 2026-12-23 | `tests/test_crash_net.py` 10 passed; live dry run ok (22 s with the daily list) | none; 2027 version checked against the reviewer's table |
| weekend_snapback | done 2026-12-23 | 7 passed; all 37 weekends April to 19 December 2026 replayed: every entry and return equal to the reviewer's; live reads ok (212 perps, 34 s) | no real weekend run yet |
| idx_vote | done 2026-12-23 | 4 passed; `wire_idx_vote.py seed`, `live` and `account` rerun; dry run for 23 December ok | use in place of 52-week Leaders and Neural Rank, not beside them (0.82 and 0.71 daily) |
| small_coin_carry | done 2026-12-23 | parity checked in a scratch script: equal to `cc.run(feas=True, dead="prev")` within 1e-15 on 19 windows; live read for 21 December gives the panel's signals exactly; `tests/test_small_coin_carry.py` passes | none |
| quarter_opener | done 2026-12-23 | `tests/test_quarter_opener.py` 7 passed: two rankings and the whole autumn window of 2026 equal the reviewer's; live dry run ok (1 s) | must be registered before the evening of 30 December |
| as_one_seller | done 2026-12-23 | `tests/test_as_one_seller.py` 7 passed: 47 days and 81 sales of autumn 2024 equal the reviewer's; live dry run ok (10 s coins, 5 s Deribit) | keys are off now (0.49 of 0.60 needed) |
| miner_all | done 2026-12-23 | `tests/test_miner_all.py` 6 passed; machine equal to the lab's am.c; live dry run ok (66 s, 134 coins) | run after `ml_crypto`; a cold cache on another computer is not tried |

## crash_net
- Trades 5/7/10/14 v, 1 hour, top 20, 0.8 target; from 1 January 2027 also the 6-coin rule. Both are the reviewer's own picks (`c4_roll.py`, recomputed
  from `V_ev_0.001_0.npy`: first of 384 on 2020-2026).
- Orders are priced one bar late on purpose. On that basis (`V_ev_0.001_1.npy`) this version made 20.4% a year, worst fall 11.5%, 2026 -3.1%.

## weekend_snapback
- Trades the average of all 30 versions, as the reviewer advises, so no yearly pick. `tested` holds the reviewer's chain (21.4% in 174 days); the average of 30
  made 28.7% in the same days at the same cost.

## idx_vote
- The half-built config had no `anchor` and an older seed (43 of 70 voters differed): the live book would have crashed. Rebuilt with `seed` on 23 December.
- `seed`: all 70 voters equal the reviewer's `core.c` (gap under 1e-15), targets equal for 235 sessions of 2026.
- `live`: the live data path against the reviewer's panel, 1 September to 22 December: correlation of targets 0.989 on average, lowest 0.955.
- `account`: `stock_book` with these orders makes 37.3% a year, Sharpe 2.20, fall 21.8% (reviewer without interest 36.7%, 2.17, 22.4%).
- January: rerun `panel.py` and `scores.py`, then `wire_idx_vote.py seed <scratch file>`. The 2027 voters are already in the config.

## small_coin_carry
- Trades N 7, 10 slots, hold 20, swap on; leave 0 in 2026 and 0.5 from 2027. Both picks come from the reviewer's capped table (`grid_feas.pkl`), best mean return
  over T-bills on the years before. The lab's own 2027 pick had leave 0.
- A daily look takes about 115 s, 87 s of it Hyperliquid's request limit. The 5% gap is logged in each pair, not acted on.

## as_one_seller
- Trades the plain rule (0.6, all three structures, every weekday), as the reviewer says; no January pick. `tested` holds his corrected chain.
- `config/round20/as_one_seller.json` is his record behind key 2 to 21 December 2026. Live bars give the same numbers for 42 days (gap under 1e-6).
- His filter for leveraged tokens also drops JUP; kept, so new days match the record.

## quarter_opener
- Fill: the true day average (exchange turnover over volume) plus a tick, the reviewer's fill, through the `bars` hook of `stock_book.Book`. Not the lab's closing price.
- Pick for January 2027: the reviewer's 24 books on 2011 to 23 December 2026 give custodians + momentum, start of the quarter, 10 names (Sharpe 0.914), the same as 2022-26.
- First trade: decided in the evening of Wednesday 30 December, bought on Monday 4 January 2027 (the exchange is closed on 31 December and 1 January).
  One evening missed = bought a session late (12.3% in the review); later than that the quarter is left out.
- Live ranking of 23 December against the reviewer's: the same but for dividends of December that his file lacks and RAJA's split, which move a few ranks.
- **Hazard for every Jakarta book on `stock_book.yahoo`**: Yahoo's ^JKSE had no bar for 22 December when asked on the 23rd. `stock_book.advance` takes its sessions from that
  index, so an account that is behind would skip such a day. This module repairs it in its own `bars`; the shared file was not touched.
- `config/markets.yaml` knows only the 7% lower limit since 20 October 2026; before that it was 15%. It matters only for replays.

## miner_all
- Can run on free live data: Binance perps (daily and hourly bars with taker volume, hourly premium, funding) and Binance spot daily bars. No open interest or long/short data.
- `wire_miner_all.py pick 1_150` and `pick 12_150` (2 minutes each): the lab's own am.c on the reviewer's `lab_drop` panel. The eight bags come out identical to the
  reviewer's. December 2026 (to the 21st) is scored as well, for the choice of January 2027. Intermediate files go to `$MINER_OUT` (default `data/cache/miner_all/wire/`).
- `config`: the reviewer's account code. Setting for 2026: smoothing 5, band 0.2% to target; for 2027: no smoothing, band 0.4% to target.
- `seed`: fills `data/cache/miner_all/` from the lab's panel, on this Mac only. Elsewhere the live job downloads 300 days of hours itself, 110 s a try.
- Parity (`check`): 300 days of members identical; the summed weights of 2 to 21 December equal the reviewer's within 0.16% of a gross of 0.97 (2026 formulas) and 0.18%
  (2027 formulas). The rest is running averages older than the 300 days kept. The reviewer's corrected return file is reproduced with gap 0.0 before the 2027 setting is chosen.
- Live read of 19 to 21 December against the lab's panel: every fact equal to about 1e-6. LISTA and FIGHT are members live and have no December bars in the lab's file, so
  HUSDT and SYRUPUSDT take their places there. That moves 3.8% of gross; correlation 0.997.
- Live dry run of 23 December in a scratch ledger: 66 s, 134 positions, gross 1.04, net 0, cost $151, no error. A second pass with a warm cache takes 23 s.
- Two real holes found while testing and closed: an exchange that answers with an empty list no longer counts as read (95% of the coins must have yesterday's bar, or the
  day is tried again), and spot gaps are not stored as "no trading". **`ml_crypto.py` still has the first one**: if Binance answers with empty lists, its books would close (read from the code, not tested).
- Run it after `ml_crypto.tick()`: it takes the hourly sums from that book's cache and asks Binance only for the rest.
- Not tried: a completely cold cache (another computer). About 4,000 hourly requests; 110 s a try, a try every 15 minutes, so its first trades come some hours later.

## All seven, 2026-12-23
- `PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_{crash_net,weekend_snapback,idx_vote,small_coin_carry,as_one_seller,quarter_opener,miner_all}.py`: 47 passed in 14 s. Ruff clean.
- Left for the lead: register `tick()` and `status()` of each module, and an entry for each rule name in `config/paper_books.yaml`.
