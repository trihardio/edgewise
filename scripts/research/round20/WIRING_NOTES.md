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

## us_shield (Winter Shield and Snapback Shield), 2026-12-23
- Files: `src/lemma/forwardtest/us_shield.py`, `tests/test_us_shield.py`, `config/round20/us_shield.json` (picks, scales, the lab's book on 21 December, 252 funds),
  `us_shield_2026.npz` and `us_shield_2027.npz` (forecasts), `tests/fixtures/round20/us_shield.npz` (297 KB). Made by `wire_us_shield.py fit | pick | check | fixture`.
- **The forecasts are not those of `us_discount.py`.** The lab used the ones of round 19's reviewer (17 facts, other fit), so they were fitted again with his code: the 2026 ones come out
  identical to his saved file (gap 0.0). 2027 is fitted on data to 21 December 2026.
- Picks for 2026 and 2027, lab's procedure: mean of three forecasts, 10 funds, 1% beta tilt, five warnings, 20% volatility; window 15 December to 15 February at 2x. Both years the same.
- Own ledger code, because `stock_book` cannot borrow or pay interest. `stock_book.play` still does splits, payouts and marks. The ledger also keeps the ten slots, the plan for the next close,
  160 daily returns of the fund book and its size.
- `check` (raw files to scores, 13 days): same funds, same top ten, same warnings, gaps under 1e-7 on 11 days and under 2e-4 on 2. The slot book from 2003 on: weights, returns and sizes equal to the lab's within 4e-6.
- Doubling follows the lab: a day's return is doubled when that day is in the window, so the money goes in at the close before 15 December and out at the last close inside. The reviewer did both one session later.
- The loan pays bills (^IRX of the day before) + 1.5% a year, idle money earns bills, as in the review.
- Tests: `PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_us_shield.py`: 10 passed in 2 s. Both accounts replay the winter of 2025-26 day by day and hold the lab's weights within 0.25% of the account.
- A new account buys the ten best funds of the evening at the day's size, doubled at once inside the window. Its size starts from the volatility of the lab's own book (`seed`), carried on without swaps.
- Dry run for the evening of 21 December (scratch ledger, 68 s, 185 MB): NMI VKI MHF BGR BMN OIA NAN PEO RMM RCS, 18.4% each for Winter (1.84x in all) and 9.2% each for Snapback. Filled at the close of the
  22nd: Winter down 0.44% and Snapback 0.21%, which is the spread.
- Scores of 21 December, live against the lab: correlation 0.989, nine of the top ten the same. All of the gap comes from 55 NAVs that still repeated the day before in the lab's file of 22 December
  06:41 New York; Yahoo corrected them later. With the lab's NAVs the live scores equal the lab's within 5e-7.
- **So NAVs are not final 5 hours after the close.** `read` waits while over 40% repeat the day before, until New York opens, then takes them as they are; the share is kept in the plan (`repeated`).
  The running Discount Snapback has only the 10% check: its AVK order of 22 December came from an old NAV (11.67, corrected to 11.44).
- 22 December 2026 has no NAVs at Yahoo, so there is no decision for that evening. For later evenings that day takes the NAV of the 21st, which came nearer to the true scores than a gap in a test on past days.
- Bid and ask of the ten funds on 23 December, two reads around 10:20 New York: 0.78% and 0.62% wide on average, against 0.40% charged. BMN and RCS were over 2% in the first. At double costs the reviewer has 16.4% (Winter) and 12.0% (Snapback).
- For the lead: `round20.status` sorts single dicts, but this `status()` gives a list, and there is no "us" group there yet (`round19.status` does both). `stock_book._lost_days` stops with a KeyError when one name
  of a request has no hourly bars (seen with GAB and XGABX together): skip a name whose hourly frame is empty.

## physical_book (Physical book, lab macro_new), 2026-12-23: NOT built, it cannot run in full on free data without a key
No module, config or test exists. Two parts have no live source:
- **Export sales of soybean meal, soybean oil, cotton and rice: only behind a key.** Asked on 23 December from this Mac: `apps.fas.usda.gov` (old pages and the new ESRQS) times out, `www.fas.usda.gov` answers 403,
  `api.fas.usda.gov` without a key answers 403 `API_KEY_MISSING`. ESMIS lists 20 FAS publications, none is export sales. The Wayback Machine has no copy of the corn or full-report page since March 2026.
  The public DEMO_KEY was not used here (this job allowed no keys); the lab got about 10 calls a day from it and the reviewer a 429 with a 9-hour wait.
  The four crops are 48% of the book's gross in 1998-2009, 24% in 2015 to March 2024, 30% in April 2024 to June 2025 and 23% since (reviewer's code rerun, equal to his file within 1e-8).
- **European gasoil (GASOIL, lead signals): no live price.** Four guessed Yahoo symbols (GAS=F, LGO=F, GO=F, QS=F) are empty. The tested panel ends on 28 March 2024; the reviewer's book still holds it on all 711 days since, at zero return,
  2.9% of gross on average. Left out, the reviewed book gives 5.4% a year, Sharpe 0.72, fall 18.2% (with it 5.5%, 0.74, 19.1%).

What can run, checked the same day:

| Input | Source, no key | Out | Check |
|---|---|---|---|
| Corn, soybeans, HRW, SRW export sales | `agtransport.usda.gov/resource/wnn7-29tu` (USDA AMS copy of the FAS data, 1999 on, by country: sum it) | Thursday; last load 17 December 17:42 UTC for the week to 10 December | 97.6 to 97.9% of 1,361 to 1,410 weeks equal the tested file within 1 t; no week missing since June 2025 |
| Gas storage | `ir.eia.gov/ngs/ngshistory.xls` | Thursday 15:30 UTC | same bytes as the lab's file |
| Degree days | `ftp.cpc.ncep.noaa.gov`, `UtilityGas.Heating` and `Population.Cooling` | daily | file of 23 December; days to the 20th in the lab's copy |
| Futures | Yahoo by contract (`ZCH27.CBT`, `CLZ27.NYM`), so rolls can be real | daily | 18 contracts asked, one or more for each of the 17 other futures, all with a bar of 23 December |
| Shares | Yahoo | daily | 46 names to 21 December in the lab's file, not asked again |

- Most of the latest differing weeks are at the turn of the marketing year, where the mirror has an ENDING and a STARTING row. The archived page's row is: exp, net, out from ENDING; next-year net = STARTING net less STARTING exp; next-year out =
  STARTING out (exact on corn 5 September 2024 and SRW 6 June 2024, the two looked at). The API file of 2025/26 holds the STARTING row. August 2022 (the failed report) also differs.
- Soft red wheat, which the blind version needs, stops on 26 June 2025 in the tested file. The mirror fills it to 10 December 2026.
- Other gaps in the reviewed file: it has no weeks from July 2025 until the new marketing year (August cotton and rice, September corn and soybeans, October meal and oil); rice has no price on 69% of its held days since April 2024.
- Until March 2024 corn, soybeans, Chicago wheat and WTI were rolled once a year, after that the panel is Yahoo's front contract. A live book must pick one and say so.

To go on, one of these is needed:
1. A key for the FAS service (Rassam's sign-up, or his yes to DEMO_KEY). With the mirror above it needs only 901, 902, 1404 and 1505: about 8 calls to fill 2024/25 and 2026/27, then 4 a week (8 at a turn of year). Gasoil still has to go, with the reviewer's word.
2. A review of a smaller rule. Untouched code with the four keyless crops only (gasoil still in, choice made again each January): 6.5% a year, Sharpe 0.80, fall 23.8%, 0.66 at 2x costs, about 0 since 2023. One extra version, tried after the
   review, not checked by anyone: not the reviewed strategy.

## tw_sales (Taiwan monthly sales: tw_sales_main and tw_sales_tpex), started 2026-12-24, in progress
- Ported from the reviewer's `review_asia_stocks/core.py` and `final.py` (late filers out from January 2026), not the lab's `tw2.py`. Files to come: `src/lemma/forwardtest/tw_sales.py`,
  `tests/test_tw_sales.py`, `config/round20/tw_sales.json` and `tw_sales.npz`, `wire_tw_sales.py` here (pick | seed | check | fixture), `tests/fixtures/round20/tw_sales.npz`.
- Live sources, all asked once on 24 December from this Mac, no key, no refusal: TWSE `MI_INDEX` (prices, P/E), `FMTQIK` (which days were sessions), `TWT49U`, `TWTAUU`, `TWTB8U` (dividends, reductions, par changes);
  TPEx `otc`, `exDailyQ`, `revivt`, `pvChgRslt`; MOPS `t21sc03` (monthly sales).
- `stock_book` cannot do a minimum fee per order, Taiwan's limit-up rule or a slot left in cash, so the trades are in the module (as in us_shield); its marks, dividends and screen are used.

## team_fund_exit (Team & Fund Exit), 2026-12-24
- Files: `src/lemma/forwardtest/team_fund_exit.py`, `tests/test_team_fund_exit.py`, `tests/fixtures/round20/team_fund_exit.npz` (45 KB), `wire_team_fund_exit.py check | fixture`. No config file: nothing in the rule refits.
- **Form: the reviewer's simple one, not the rolling chain.** Short 10%, long BTC and ETH 5% each, half out after 7 days and half after 14, 50% stop. The chain picks 5 of 108 versions again every half year,
  some long, some with ten look-alike coins as hedge; the simple form has no picks and is the one his luck checks were made on. Tested: 32.5% a year, Sharpe 1.49, worst fall 22.3%
  (2023 +21.1, 2024 +59.2, 2025 +73.6, 2026 -6.3). `halt_pct` 28.
- Posts: t.me/s of lookonchainchannel, OnchainLens and ai_9684xtpa, no account or key; all three answered on 24 December. BlockBeats is left out: the lab has it only to 6 November 2024, so 2025 and 2026
  rest on these three. On the three alone 2025-26 is +74.0 and -6.3.
- `check`: all 18,280 saved posts give the reviewer's 671 team events, none missing, none extra. 1 January 2025 to 23 December 2026 through `tick`: the same 155 trades, the account within 0.004% at every
  one of 4,329 looks (the reviewer sizes the second half after paying the first half's costs, here both are the same size).
- Tests: `PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_team_fund_exit.py`: 12 passed in 2 s. Without the stop the account goes below zero on RAVE; with it that trade costs 57% of its size.
- Live dry run (scratch ledger, 23 December 17:12 UTC): 8 s, 3 t.me pages and 3 Binance requests; it shorts HYPE (OnchainLens 8637) with the BTC and ETH hedge. The reviewer's account would also still hold LINK from 19 December.
- Differs from the review: fills at the middle price when the look runs, not at the open; pays the real half spread when that is wider than the tested slippage; posts missed while the Mac slept are taken
  up to 24 hours late, older ones left (`skipped_bars`). A quiet or refused channel is shown as an error and tried again every 15 minutes; stops and exits go on without it.
- The stop is looked at every 4 hours, as tested. No order rests between looks: a coin that jumps inside 4 hours closes wherever it is then.
- Not checked: posts deleted before a look, whether a channel changes its style, a Telegram block after weeks of use.

## watched_winners (Watched Winners, lab attention), started 2026-12-24
- Follows the reviewer's rebuild (raw page-count ratios, his four measures, his menus), because the tested figures shown are his: 16.8% a year, Sharpe 1.17, fall 16.7%.
- One account in dollars with three parts, not three accounts: the money split between markets, the stop level and the figure without attention only exist for the joined book.
- **The official API gives articles by day only** (`hourly` answers 400), so a day is a UTC day, not the tested 20:00 to 19:59. Every market reads the views of the day before (reviewer: all views a day late 17.0%, Sharpe 1.10, fall 17.3%).
- Redirect titles hold under 1% of the views (DOGE, BTC): the main title is enough. Agent `user` matches the tested counts (BBCA id, BBCA en, BUMI: mean within 2%, daily correlation 0.93 to 0.98). DOGE and SOL differ in
  autumn 2026 (0.68 and 0.45 a day): the tested hourly files then still held traffic that Wikimedia later marked as automated.
- Wikimedia's published limit since 2026 for a reader without contact details in its User-Agent: 10 requests a minute (200 with them). About 480 articles a day are needed (IDX 130, coins 60, US 290): about an hour, spread over ticks and over three times of day.

## kickoff_short (Kick-off short, lab wildcard), 2026-12-24
- Files: `src/lemma/forwardtest/kickoff_short.py`, `config/round20/kickoff_short.json`, `tests/test_kickoff_short.py`, `tests/fixtures/round20/kickoff_short.npz` (167 KB),
  `wire_kickoff_short.py config|fixture` (makes the last two from the reviewer's `fan_book.py`; run `config` again each January on fresh lab data).
- State: done, not registered. `tests/test_kickoff_short.py` 6 passed in 1 s. Live dry run in a temporary ledger ok: first look 18 s and 23 requests, an idle tick under 1 ms.
- Parity: the 26 matches of 5 to 19 April 2026 played through `tick`: forecasts equal to the reviewer's within 0.0006 points, sizes within 0.2%, the net return of each of the
  13 sales within 0.001 points. Clubs that kick off at the same minute share the day's room in another order than the review's sort (chance there).
- Choice (reviewer's procedure, best 4 of 24 by past Sharpe since 2022). 2026: 24 h margin 1% by edge, 6 h 1% equal, 24 h 2% equal, 6 h 0.6% equal.
  2027, on data to 21 December 2026: 24 h 1% by edge, 6 h 1% equal, 6 h 0.6% equal, 24 h 0.6% by edge.
- Sources, no key: ESPN club schedules (`season=` played, `fixture=true` ahead), jolpi.ca for Formula 1, Binance spot bars and order book, and Binance's public margin list
  (`bapi/margin/v1/public/margin/vip/spec/list-all`). BAR, LAZIO and PORTO are not on that list, so they are skipped; they still feed the average of all clubs.
- **Borrowing is never confirmed.** The list gives the limit and the interest of an account, not what is left tonight. `binance.com/en/margin-data` answers a script with an empty
  202, and that was left alone. Every sale is logged "borrow not confirmed" with the limit, the interest and whether the list answered.
- Different from the reviewed run: (1) fills walk the order book once, where the review took the average of all market sales in the ten minutes before kick-off and of all market buys
  in the ten minutes at the exit; (2) the cost forecast takes the wider of tick and live spread, as `fan_today.py` does; (3) today's borrow limits hold for all eight tokens, the
  review's 32.8% let the perps of SANTOS, ASR and ALPINE pass; (4) for a kick-off on the hour the last price stands in for the open of that hour. (4) alone on the review's record:
  35.2% a year, Sharpe 2.43, worst fall 8.0%. With today's limits and spreads the reviewer counts about 21% a year on $5,000, not 32.8%.
- The account starts at 5,000, the shared `flow_book.status` and `cascade_rebound.record` at 100,000: the module corrects its own figures, no shared file was changed.
- Not checked: a real match night, Formula 1 2027 (jolpi.ca has no 2027 races yet).

## tw_sales, finished 2026-12-24 (replaces the source line of the section above)
- Files: `src/lemma/forwardtest/tw_sales.py`, `tests/test_tw_sales.py`, `config/round20/tw_sales.json` (picks, late filers, holidays of 2027), `config/round20/tw_sales.npz` (25 months of sales to November 2026, 245 KB),
  `tests/fixtures/round20/tw_sales.npz` (335 KB). Made by `wire_tw_sales.py pick | seed | check | fixture`.
- **MOPS is not used live.** `mopsov.twse.com.tw/robots.txt` says `User-Agent: * Disallow: /`; the lab and the reviewer read about 1,000 pages there, and two more were read here before this was seen. The same figures are in the
  exchanges' open data, `mopsfin.twse.com.tw/opendata/t187ap05_L.csv` and `_O.csv` (no key; no robots.txt, 404): all 1,990 companies of November equal the lab's pages, sales and year-ago sales, and so do the October figures in it.
  It holds one month only, so each month is kept in `data/cache/tw_sales/`; one missed month is filled from the next file, two missed months stop the book with an error.
- The file carries the day it was made. Copies in the Wayback Machine: made on 13, 15, 16 and 17 of a month, seen the same day at 12:15 (main host, October 2024) and 17:12 and 18:27 Taipei (TPEx's API). `openapi.twse.com.tw` is a day or more behind, so it is not used.
  **No copy from an 11th was found**: that the file is complete that evening is likely, not seen. The module wants a file made on the 11th or later with 97% of last month's companies, else it tries again every 30 minutes.
- Picks, lab's procedure (best Sharpe of 27 on the months before) on the reviewer's books: main `mix_10_4` for 2026 and 2027; TPEx `mix_40_2` for 2026, `mix_20_4` for 2027. 2027 uses data to 21 December (last full month ends 14 December).
  Close calls: main 1.094 against 1.075 for `mix_20_4`; TPEx 1.144 against 1.138 for `four_40_2`. The lab's own code, with the two faults the reviewer found, gave `mix_20_4` and `sales_40_2`.
- `check`: 1,200 month x version on the main board since 2007 and 720 on TPEx since 2015: every list of names equal, weights within 1e-17, 103,530 limit-up and limit-down answers all equal.
- Live replay of 11 to 23 December in a scratch ledger: both boards buy exactly the reviewer's fresh-start names; one TPEx place stays in cash (3285 opened limit-up).
- Not in the review, added because a live book needs it: a held company missing from the sales file is kept, not sold; a stock without a line on either board for 240 days is written off at 70% (the review took 30% off at once when it never came back);
  TPEx par changes are read too (the reviewer had none); dividends stay in cash until the next month's orders; a missed evening is made up on the next one (the lab: a whole month late still made 15.2% instead of 22.8%).
- Tests: `PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_tw_sales.py`: 21 passed in 1.3 s.
- For the lead: `round20.py` needs a "tw" group in `STOCKS`, `tick` and `status`. `stock_book.py` needs nothing (the module adds its own venue "tw" when imported). The Strategy Tester hides a book whose market is not in its list, so `ui/src/tester/StrategyList.tsx`
  GROUPS, `ui/src/tester/BookView.tsx` MARKET and the type in `ui/src/api.ts` (line 74, and `Market` on line 6) each need `tw`. Currency is free text: TWD shows as it is.
- Entries for `config/paper_books.yaml` (checked with `books.listing`: both get a C, for the fall over 25%):

```yaml
tw-sales-main:
  name: Taiwan Sales, main board
  round: 20
  review: HOLDS
  what: Once a month, buys ten companies on Taiwan's main stock exchange whose monthly sales have just jumped, one day after all sales are public.
  warning: It fell 61.7% in 2008, so be ready to see more than half the money gone. Plan on 15 to 18% a year. The same bet as Taiwan Sales, second board, so with real money both share one budget.
  years: {2007: 44, 2008: -44, 2009: 146, 2010: 24, 2011: -28, 2012: 12, 2013: 73, 2014: 31, 2015: 7, 2016: 43, 2017: 24, 2018: 3, 2019: 21, 2020: 41, 2021: 50, 2022: -12, 2023: 110, 2024: 70, 2025: 14, 2026: 15}
tw-sales-tpex:
  name: Taiwan Sales, second board
  round: 20
  review: HOLDS
  what: The same monthly sales rule on Taiwan's second board (TPEx), with twenty smaller companies from January 2027.
  warning: A long shot. It fell 42.7% at its worst, and holding Taiwan's market with borrowed money would have earned about the same. The same bet as Taiwan Sales, main board, so with real money both share one budget.
  years: {2015: 12, 2016: 20, 2017: 54, 2018: -3, 2019: 46, 2020: 71, 2021: 68, 2022: -13, 2023: 61, 2024: 26, 2025: 23, 2026: 7}
```

## upgrade_fade and prize_fade (lab wildcard), 2026-12-24
- Files: `src/lemma/forwardtest/{event_notices,upgrade_fade,prize_fade}.py`, `tests/test_{upgrade_fade,prize_fade}.py`, `config/round20/event_fades.json`, `tests/fixtures/round20/event_fades.npz`
  (364 KB). Made by `wire_wildcard.py picks | check | fixture` (through heavy.py; `WILD_OUT` = scratch folder for its intermediate files; run `picks` first).
- `event_notices.py` reads 6 Binance catalogs and 4 Bybit lists twice an hour (minute 22 and 52) and the texts that can hold an hour, 12 a look. Both parsers of the review run on every notice.
  `upgrade_fade.py` holds the account of both books; `prize_fade.py` only its events, picks and figures.
- `picks`: the reviewer's joined lists and engine, gap to his saved returns 0.0. 2027 is the same choice (five best past Sharpe) on data to 21 December 2026.
  Upgrade 2027: under +10% in 72 h with 168 h BTC+ETH by volatility and equal, 96 h BTC+ETH equal and by volatility, 168 h unhedged by volatility. The lab's own engine picks four of these and 96 h alts instead of the unhedged one.
  Prize 2027: ends, under 180 days, 168 h and 96 h BTC+ETH; under 60 days 168 h BTC+ETH; under 180 days 96 h alts; starts and ends under 60 days, 96 h BTC+ETH; all by volatility. The lab's own engine shares two of these five.
- `check`: the reviewer's parser gives his events exactly (907 of 907 upgrades, 1,578 of 1,578 prizes); the lab's parser 606 of 610 upgrades and 702 of 712 prize ends at the same hour.
- **Fault in the reviewed prize list: 183 of the lab's 597 starts do not stand at the same hour here, nearly all because they lay before the notice came out.** Counted from the notice, the reviewer's engine makes 28.6% a year,
  Sharpe 1.27, worst fall 24.5% (2023 +0.1, 2024 +18.8, 2025 +167.8, 2026 -14.7) against 31.8%, 1.35, 21.4%. The upgrade list as the live reader has it: 20.5%, 0.98, 19.4% against 18.7%, 0.90, 19.7%.
- Bybit's `dateTimestamp` is no release time: on 23 December 29 of the 50 newest campaigns had midnight, and `publishTime` was 19 hours later at the median. So part of the reviewed Bybit starts were still early. Ends are not affected.
  Live, such a start is entered up to 6 hours after that midnight or counted as missed. No 2026 setting uses starts, one of five does in 2027.
- An hour counts only if its text was read before it. Text versions are kept with the moment of reading; notices with an hour ahead are read again daily and in the last hour.
- Costs as reviewed, on the dollars at entry; the alt hedge also pays 0.07% on its hourly reset. Bybit's fee is 0.055%, the review charged 0.05% everywhere, kept.
- 1 January: open trades run to their own end; new events take the new year's settings. The review switched all at once.
- Tests: 12 passed in 13 s. 108 setting-trades (80 upgrade, 28 prize) of events from 5 to 26 October 2026, with the picks of both years: same coins, hours and shares; returns within 0.02% (alts up to 0.4% lower, the reset cost).
- Live, scratch folder, 24 December 01:14 to 01:35 Kuala Lumpur: 902 notices, 101 texts, 84 of 84 equal to the lab's copies. The first reading takes nine looks of about 25 s; later ones 10 lists, about 15 s (estimate).
  A due upgrade takes 83 s (every coin's hours for the average coin, and the daily list of alts), an open book 4 s an hour, a prize about 1 s plus the alts.
- Not checked: a real event on the live clock, a Bybit perp held live, a notice whose hour changes.

## big_money_lean (Big Money Lean, lab insider_crypto), 2026-12-24
- Files: `src/lemma/forwardtest/big_money_lean.py`, `tests/test_big_money_lean.py`, `config/round20/big_money_lean.json` (the 20 versions of each half year), `tests/fixtures/round20/big_money_lean.npz` (234 KB).
  Made by `wire_big_money_lean.py pick | seed | fixture | check`. Trades the rolling chain (20 of 486 versions), the one behind the reviewer's 52.7%.
- `pick`: his saved versions give his chain again (52.7%, Sharpe 1.84, fall 20.8%). The choice for 1 January 2027 uses fills to 22 December 2026, eight days short; 15 of its 20 versions are the ones of July.
- **Clock.** Binance stamps a day with its END, Gate with its START. Checked live on 23 December on about 2,800 values a ratio at Binance and 3,090 at Gate: median gap to the reviewer's same day 0.0007 to 0.0018 at Binance (his archive ends at 23:55)
  and 0 at Gate, 0.04 to 0.08 (Gate positions 0.013) to the day before or after. The tests fail when either stamp is moved by a day.
- Gate's daily row of the running day showed the value of its first minute at 17:00 UTC, so the newest day is read from the hourly row 23:00, never from the daily one.
- Weights: his values give his weights on eight December days for both half years (gap under 1e-6). `check`, the venues' own answers with 30 days of history, 21 December: correlation 0.970 with his weights, and 0.9989 (gaps 2.7% of gross)
  once both use the same members. **His December list is wrong in three places**: JUP, O and 牛来 have 2 of 30 November days in his panel, so BIRB, CRV and SHELL stood in for them, without Binance values. The live list is right.
- No state is kept: the band's memory comes from up to 120 days of values in `data/cache/big_money_lean/`. 30 days (a new computer) differ by up to 1.7% of gross, 60 days by 0.2%. `seed` filled this Mac from his panel to 29 November and from the venues after that.
- Own `tick` instead of `flow_book.tick`: **the shared one closes every coin that is missing from Binance's price list, so an empty or short list would close a whole book at the last prices** (read from the code, tested here for this book only).
- Dry run, 23 December 17:27 UTC, scratch ledger: 43 longs, 44 shorts, gross 1.00, net 0, cost $146. A normal day 37 s (about 100 requests at Gate one at a time, 300 small ones at Binance), a cold start 153 s, nothing due 0 s, 150 MB.
- Closest books: Flow Machine 0.19 daily, Flow Book v2 0.23 weekly. Against today's positions of the running coin books the weights lean the other way (cosine -0.17 to -0.29 with the flow and ML books).
- Tests: `PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_big_money_lean.py`: 15 passed in 10 s. Ruff clean.
- Not seen yet: a run at 04:02 UTC (whether Binance's 00:00 value is out by then is the lab's word: out at 00:10), a turn of the month live, whether Gate corrects old values (values are kept as first read, so it can be checked later).

## filing_drift (Filing Drift, lab us_fundamentals, simple form), 2026-12-24
- Files: `src/lemma/forwardtest/filing_drift.py`, `tests/test_filing_drift.py`, `config/round20/filing_drift.json` (SEC tag list, spreads by size), `filing_drift_2026.npz`,
  `filing_drift_2027.npz` (the lab's 12 models), `filing_drift_seed.npz` (9,401 scored filings, 5 December 2025 to 17 December 2026, 508 KB), `tests/fixtures/round20/filing_drift.npz` (141 KB).
  Made by `wire_filing_drift.py config | check <folder> | book | fixture <folder>`.
- For the lead: `filing_drift.tick()` and `filing_drift.status()` (one dict, venue "us"), rule name `us-filing-drift`, ledger `us_filing_drift.json`. Halt 26% (1.25 x 21).
- 2027 models: the lab's own `model_2027.pkl`, written without pickle. Fitted on filings to 30 September 2026 (its source stops there) and prices to 21 December 2026. Autumn 2026 filings are not in the fit.
- Account (`book`, 2016 to 21 December 2026 on the lab's scores and survivor-free prices): 19.0% a year, Sharpe 1.48, fall 21%, 826 trades, 56.3% winners. Reviewer: 19.2%, 1.50, 21%. Daily correlation 0.993.
- Scores (`check`): 110 filings of the last 250 sessions read again from data.sec.gov and Yahoo. Correlation 0.981, median gap 0.0000. 64 of 71 picks over 0.98 are over it again, 0 of 39 others are.
  Autumn only: 15 of 16 picks. With the lab's facts the answers and scores are the lab's (gap 1e-7 and 1e-4).
  What differs: the SEC's numbers have items of the notes (research spending, debt) that the lab's source left out. 4.5% of the 8-K times in the lab's table are 4 or 5 hours late; live they are right.
- Insider buying: set to zero everywhere it changes 0 of 73 picks, so Form 4 files are read only for small companies over 0.90.
- The seed has only $50-300m companies for October to December 2026, as in the lab's live run. Hiding the big ones of autumn 2025 the same way changed 1 of 73 later picks. New filings of every size join it from now on.
- 8-Ks sent before the open of the next morning count in the test and are not seen live: 1.6% of small companies' filings, 2 of 73 picks.
- Companies with two share classes have only an old share count at the SEC (HOV: 2023), in the lab as well, so their size can be wrong.
- Dry run for the evening of 22 December (scratch folder): 38 requests to the SEC for three evenings, 20 to 25 s a tick, 214 MB, no error. 13 filings scored, best 0.868 (MU), so no order and no holding.
- Bid and ask: Yahoo had only placeholders (about 27% a side) for 8 of 14 past picks on 23 December, 12:25 New York. Quotes over 3% a side are not used: tested estimate, "spread not seen". The six real ones averaged 0.51%, the estimate for
  them 0.98%. A better free source is needed to settle the cost.
- **`stock_book._lost_days` misses a lost day when one name of the request has it** (22 December: MFDB had it, IWM and SPY did not, so nothing was rebuilt). `gone` should be the days most names lack:
  `raw.xs("Open", axis=1, level=1).notna().mean(axis=1) > 0.5` in place of `.any(axis=1)`. This module asks a second time instead (`bars`). The other US books on `stock_book.yahoo` can still skip such a day.
- **`stock_book.next_open` knows only the 16:00 close.** On 24 December 2026 New York closes at 13:00, so a book with `until="close"` could still order until 15:45 at a price already known. This module has its own `deadline`.
- Not tried: a busy evening (up to 490 scored filings, mid November and early March): by these times one to two hours of reading, 20 s a tick. No real fill yet.
- January 2028: fit the models of that year with `us_fundamentals/models.py`, then `config`.
- Files: `src/lemma/forwardtest/watched_winners.py`, `tests/test_watched_winners.py`, `config/round20/watched_winners.json` (lists, picks), `watched_winners_seed.json` (start state), `tests/fixtures/round20/watched_winners.npz`,
  `scripts/research/round20/wire_watched_winners.py` (`coins | picks | seed | config | check | fixture`; intermediate files in `data/cache/watched_winners/wire/`).
- Picks: the reviewer's menus and `chain()`. 2027 on data to 21 December 2026; for that the coin panel was carried on from 30 November (overlap equal within 1e-7) and the coin grid run again (equal to his within 4e-5 up to
  30 November). The IDX book without attention is his `none.py`: 12 random draws, five versions each, returns equal to his file (gap 0.0).
- Parity on full panels (`seed`, `check`): 45 random and 7 attention IDX versions replayed from 2006 with the live `step` against his C program: usually under 1e-4 a day; the few larger gaps come from one lot bought or not with the last
  rupiah. Coins: 13 versions, 40 days, weights identical. US: the list of 21, 14, 7 December identical, picks of 21 December identical in all 15 versions, returns of 18 December equal to 7 digits.
- US list: 1,373 issuers alive on 21 December with an article and over $400m. Shares outstanding are those of that day (splits applied), so a buyback or an issue does not move the $1bn bar until the list is made again.
- Live path against the lab: IDX with the live price feeds and the lab's views, 1 July to 22 December 2026 (123 sessions): correlation 0.9998, +3.2% against +2.8% in the C program, breadth equal on every day. US winners of
  21 December from Yahoo: 62 or 63 of 63 the same. Coins with the official views a day late against the tested ones over 299 days: weights correlate 0.85, 20% of the money sits elsewhere; the five of 2026 made 16.3% live and 15.4% tested.
- Costs of a day: IDX 5 to 10 s, coins 16 s, US bars in five looks of about 40 s each (176 s in one go: Yahoo is slow, so `us_panel` takes 300 names a look), then the page views at 9 a minute at most, up to 10 s a look.
- Money split: a new account is split by the 126 days before its first day. Then on the first day of each month, as tested.
- Holidays: SPY and ^JKSE are asked first. After the opening the account marks the day and goes on; until then the line shows "no session yet".
- Not reproduced: when a US stock is suspended without a deal the test halves it; the live account books it out at its last price after ten sessions without a bar.

## watched_winners, finished 2026-12-24 (not registered)
- The lines above from "Files: `src/lemma/forwardtest/watched_winners.py`" to "last price after ten sessions without a bar", which stand under filing_drift, belong to this module too.
- To register: `watched_winners` last in `round20.STOCKS["us"]` (it is slow), an entry `watched-winners` in `config/paper_books.yaml`. The app only knows idx, us and crypto, so it shows as "US stocks" until a mixed market exists
  (`MARKET` in `ui/src/tester/BookView.tsx`, the type in `ui/src/api.ts`, the venues in `tests/test_round20.py`, then `VENUE = "mixed"` in the module).
- Tests: 16 passed in 9 s. New: three weeks of daily ticks, after which the US account stands within 0.02% of the tested arithmetic marked at the same close; a stock that was taken over is booked out and never ordered.
- Dry run in a scratch folder, 23 December 2026, 17:26 to 18:29 UTC: IDX no order and no holding (breadth is off), coins nothing, US 262 names for the session after 22 December, 96.4% of the US part; the largest are DIS 2.7%, LIND 2.6%, DGX 2.4%,
  CRAI 2.2%, LYV 2.1%. The rest is the share of eight picks that were taken over since. Money: IDX 42.0%, coins 18.6%, US 39.4%.
- Reading the 294 US articles took 37 minutes at the limit of 10 a minute. The whole day needs about 485.
- MKTX and IRDM were still picked this autumn and are not on the list: Yahoo has no trade after 17 and 16 December, they are gone.
- BRK-A costs more than its share of the $1m unit, so whole shares never buy it (0.4%).
- Before January 2028: new article list, picks and start states (`picks`, `seed`, `config` on fresh lab panels). Without them 2028 keeps the choice of 2027.
- Not seen: a real fill on the live clock, the hour at which Wikimedia publishes a finished day (the count of the 22nd was there at 17:03 UTC on the 23rd), real US spreads against the 0.05% charged.
