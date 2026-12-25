# Round 23: 78 faults found by the labs

Taken from the labs' answers (`all_final.json`), unedited.

## costs_stocks
- scripts/research/round22/review_us_books_2/base.py, hedged(): borrow and trading cost of the IWM short are fixed arguments, so every 2x-cost figure of the hedged Filing Drift books leaves the hedge at 1x. Doubling them takes about 0.4 points a year.
- src/lemma/forwardtest/us_discount.py (Discount Snapback): at the 0.45% spread Yahoo shows, which the account now pays at least, my run makes 14.5% a year instead of 21.5% at the tested spread. Its bar for a swap still uses the tested spread; a bar of 4x costs instead of 2x keeps 14.6%, and 9.3 against 2.4% at twice the seen spread.
- scripts/research/round22/review_idx_books_2/vb.c line 34 and scripts/research/round22/idx_books_2/eng.c weekly(): the reviewer's voter buys only from the best K names, the lab's takes the next in rank when one is held. Neural Three makes 42.8 against 43.2% a year. I did not check which one the live code matches.
- My own slip: the first run of prep_ix.py wrote its arrays into scripts/research/round22/review_idx_books_2/data/ix, because a star import replaced the folder name. I moved the folder to my lab at once and fixed the script. A listing showed only my files in it and no other file there changed; the date of that data folder did.

## costs_crypto
- src/lemma/forwardtest/flow_book.py:196 trade_to has no band: Big Money Lean (big_money_lean.py:278), Lean on OKX (lean_okx.py:219), ML Book and Winner Picker (ml_crypto.py:364) and the list books without their own band trade every coin to its exact target daily. Tested cost 5 to 12% a year with memecoins at 1%, 3 to 6% at 0.15%
- src/lemma/forwardtest/gate_crowd.py:231 states no band, every coin goes to its target: 7.7% a year in costs, 4.1% with the gap (memecoins at 1%)
- scripts/research/round22/portfolio/pairs_coin.py: the plan uses both leans with a rolling cost band (lean_two), but the two live lean accounts have no band. As they trade today the aggressive plan at 2x costs is 7.8%, not 9.6% (my simulator, memecoins at 1%)
- scripts/research/round22/coin_books_2/books.py sets band=0 for Miner All, but config/round20/miner_all.json gives the live book a 0.2% band for 2026 and 0.4% for 2027. Round 22's band gain of +2.9 for the miner is measured against a form that does not run
- src/lemma/forwardtest/flow_v2.py:132 and the 2026 and 2027 settings of miner_all trade to the target when outside the band; going to the band's edge was better in every family tested
- Memecoin cost is not the same everywhere: lean_all.py:86 charges 1%, flow_book.py side_cost 0.15%. That one number moves the six-book plan at double costs by 2.8 points (9.6 against 12.4) in round 22's form

## crash_guard
- scripts/research/round22/portfolio/crash.py line 6, and the CRASH table in scripts/research/round22/portfolio/mix22.py: the crash loss puts every long at its low of the day and every short at its high of the day, at different minutes, and books it as lost for good. On 1-minute prices the two books together were never more than 0.1% down on 10 October 2025 at 1x (1.4% with low and high of the same minute), against 26% assumed. It is a stress figure, not a measurement. Scaling it by 0.75 alone moves the 2x account by 2.7 planned points.
- scripts/research/round22/portfolio/mix22.py, functions lost and gross: Flow and Lean are added up without netting. Netted coin by coin the 10 October 2025 reading is 21.3%, not 25.7%, and positions are about 13% smaller.
- My own slip: I looked up data.binance.vision/robots.txt after the minute download, not before. It does not exist (404).

## us_desk
- The task said nobody had reviewed Report Day. Round 22's reviewer did review it alone (HOLDS, 12.4%, worst fall 17%) and saw daily results to September 2026 (scripts/research/round22/results/all_final.json, revs.us_books_2); only its sum with Filing Drift was unreviewed. So March 2026 on is fresh for fills only.
- The cost charge of scripts/research/round22/us_books_2 (final Report Day: two half-spreads plus 20 bps at the opening, about 66 bps a round trip on average) is far above what an auction-in, auction-out order costs: 712 measured openings were 6.0 bps worse than the first print.
- The repaired US report table (scripts/research/round22/review_us_dead/data/E_new.parquet) has almost no reports after 11 September 2026 and the added live rows are small companies, so any large-company report book shows no trades in the autumn 2026 season.
- data/cache/filing_drift/past.parquet holds live scores of only 32 large, cheap-to-trade reports since 12 September 2026, so the live code cannot feed Report Day yet.
- LSE Data's US ticks contain only trades (kind = trade), although the docstring of scripts/research/round22/ndx_stocks_in_play/ticks.py says they carry bid and ask.
- The LSE limit of 60 calls a minute is shared by all labs; I skipped about 780 older reports, so minute bars cover 500 Report Day reports from March 2023 to February 2026 and 298 session reports from November 2017.

## nq_shares
- scripts/research/round22/nq_day/late.py:8-18: the quarter of the Sharpe blamed on 15 minutes of delay comes mostly from moving the night half to 16:15 and 09:45. The day half alone in shares loses 0.04 to 0.06 Sharpe.
- scripts/research/round22/nq_day/lib.py:69-70 (after_full): counts sessions from the price file itself, so a 24/7 feed such as a Binance perpetual makes every Monday look like the day after a half session and drops its night. Harmless for futures and shares.
- LSE Data charges a 5-minute download at its 1-minute row count (QQQ 2025: 52,000 rows returned, 263,633 counted). The vault note vault/80-Data-Sources/LSE Data.md does not say so.
- src/lemma/data/lse.py:107: the 60-calls-a-minute counter is shared by all processes, so one lab's loop makes other downloads fail with 429; spread.py and fetch.py needed their own retries.
- Yahoo's quote for QQQ on 24 December after the close gave bid 717.24 and ask 717.49 against a price of 680.84, and states a delay of 15 minutes while calling itself real time. Do not use its bid and ask outside the session.
- scripts/research/round22/portfolio/mix22.py treats the Nasdaq Day Book as needing its own US dollars, although its day half holds nothing overnight; that hid most of its value.

## all_versions
- config/round19/flow_machine.json: one layer a year is chosen between two whose past Sharpes differ by 0.01 to 0.05 (2027: 2.30 against 2.29). The chain made 31.9% a year; the two layers held alone made 36.3% and 35.0%.
- config/round19/unlock_short.json: the January choice has no skill (rank correlation past to next year -0.04). It made 8.1% a year, and four of its five picks were other versions than the one held now. Round 22 had already flagged the single version.
- config/round20/miner_all.json, `setting`: the January choice of smoothing and band has no skill (rank correlation -0.19; the pick beat 36% of the 14 settings).

## paper_gap_2
- URGENT, src/lemma/forwardtest/stock_book.py:94 (_lost_days) with us_engine.py:163: Yahoo lost the 24 December close of SPY, QQQ, SMH, TLT, GLD, BIL, TQQQ and others. The app rebuilds the day from hourly bars but leaves 'Adj Close' empty, and the Engines ask for that column. A and B have failed every 30 minutes since 10:01. If Yahoo does not mend it by Monday 28 December 22:30 local they miss a decision, and Engine A is one of the plan's six books. Filling the empty adjusted close with the day's close gave Engine A its targets at once (tried only in scripts/research/round23/paper_gap_2/adj_fix.py). us_discount.py:71 reads the same column, so rev5, off_high and vol would turn neutral without a message on a rebuilt day. Another tab is editing stock_book.py now, so line numbers may move.
- Stop rules that close an account for good at about 1.25 x the tested worst fall (lean_okx.py:49, lean_all.py:48, gate_crowd.py:47, coin_ban.py:45, big_money_lean.py:51; closing in flow_book.py:225): in simulated years where the book earns its plan, they end Lean OKX in 62%, Lean All 42%, Gate Crowd 41%, Reopen Fade 36%, Lean 30%. 27 of 68 accounts are over 10% (stops.csv). Repair: let a stopped paper account go on, marked 'no real money'.
- src/lemma/screener/crypto.py:52, 193, 204 against data/binance_budget.py:32: while the Screener table is being refreshed it asks for 515 coins' open interest every 5 minutes, out of 900 requests allowed. Flow v2 needs 450 and Flow Machine 150, so they failed with 'only 122 of 150 coins answered' and traded about 20 minutes late on 25 December, $250 with the list twin. The cause is worked out from the request counter (it stood at 515 at 00:20 UTC), not from a log.
- src/lemma/forwardtest/books.py:90-99 (start) and flow_book.py:42 (AFTER = 120): one thread serves all books. By the file times it came by about 17 seconds before Flow v2 may start, then spent four minutes on Unlock Short, the ML books and Miner All.
- flow_v2.py:329, flow_machine.py:306, ml_crypto.py:368: status() leaves out the 20% stop of four accounts, so their cards show none.
- ml_crypto.py:46: ML Book's card and grade use the lab's 21.5% a year and Sharpe 1.93. The reviewer's figures are 5.9% and 0.67, and his yearly returns stand beside them.
- stock_book.py:332: a new Jakarta account cannot make its first orders over a holiday. Vote Book sooner and both Nine Books wait for the close of 28 December.
- flow_book.py tick() and ml_crypto.py: the ledger's time is when the work began, while prices are read up to about 90 seconds later. 28 coins of four books lie outside the minute bar of their stamp; the early stamp is the likely cause.
- Data trap for every lab: HEI, MOVR, PNUT, GUA and LYN stopped trading on 14 to 17 December and are missing from today's Binance list. Without them Winner Picker's December reads -4.2% instead of -8.1%, and Lean's +1.0% instead of +3.1%.
- Repaired since round 22 and seen working: Venue Fade's average account sold NOT at the price of 00:00:05 UTC.

## one_account
- src/lemma/forwardtest/idx_vote_early.py:16: by its own note the live Vote Book account credits no interest on idle rupiah, while the tested series credits 80% of the bank rate. Worth 2.0 to 2.7 points of that book a year, so paper will look that much worse than the test for no trading reason.
- scripts/research/round22/portfolio/pairs_idx.py:13: Neural Three is simulated with rate=0*t.rate while the Vote Book beside it gets interest. Effect 0.4 points a year of that book.
- scripts/research/round22/portfolio/mix22.py, pots() and forward(): books of one place are evened out every day for free. Harmless to the plan (my paid version gives 17.65% and 35.4% against 17.7% and 35%), but it hides that daily evening-out would cost 1.1% a year.
- config/paper_books.yaml lists 68 accounts; I found no daily returns series for crypto-weekend-snapback and crypto-weekend-snapback-late, so neither can be compared with the rest.

## idx_weak
- scripts/research/round22/idx_books_2/flags.py line 17: k.asof is a method of the table, not the column, so the script stops with AttributeError after the report flags are saved; the bond, due and mgmt flags its header promises are not written by it. Use k["asof"].
- scripts/research/round21/idx_reports/data/events.parquet: column t counts rows of round20/idx_improve/data/np/idx.npy, not of the repaired table in round22/idx_books_2/data/new. Joined to the wrong day index, every report lands about two years early without an error. It happened to me at 07:35 and I redid the affected runs.
- idx.id sharia index page: the list valid from 1 December 2026 was uploaded there only on 21 December 2026 (round22/idx_books_2/data/issi/list_2026.json). round22/idx_books_2/issi.py dates lists by the notice, so a live reader of that page can be three weeks late.

## commodities_2
- scripts/research/round22/picks_commodities/cn_west.py (the line that builds pr): Chinese returns are empty on Chinese holidays, so cr - r drops the West's moves on about 18 days a year but keeps China's catch-up day. This made 0.72 out of 0.32.
- scripts/research/round22/picks_commodities/cn_west.py: cr.reindex(r.index) also drops China's moves on days the West was closed. Small effect: 0.76 instead of 0.72.
- scripts/research/round19/macro/data/e_px.parquet and e_chg.parquet: commodity prices after 28 March 2024 cost Trend-carry 2.4 to 3.8 points a year (Sharpe -0.02 against 0.22 to 0.36). The bond and share index prices in it are right (weekly 0.98 to 1.00 with real funds).
- Data: ALUM.L (London aluminium fund) has an unchanged close on 34 to 63% of days from 2009 to 2018; tests of aluminium before 2019 rest on stale prices.
- Sina's main-contract series (symbol 0) jumps when the contract changes: up to 19% a year of false drift for iron ore. commodities_2/base.py cn_cont() repairs it (63-day sums 0.97 to 1.00 with single contracts).

## wildcard
- Data: the Hugging Face copy of HistData minutes (elthariel/histdata_fx_1m) says UTC but is New York time plus 5 hours to 2018 and the London wall clock from 2019, so summer is an hour off. Repaired in scripts/research/round23/wildcard/fxlib.py, function hist
- Data: the Hugging Face copy of Dukascopy minutes with spreads (loppy03/fx-ticks-dukascopy, 1min files) says UTC but is New York time, 4 or 5 hours off. Repaired in scripts/research/round23/wildcard/spread.py
- Data: HistData AUDJPY before 2017 has wrong ticks that give moves of 30 to 40 bp on average; filter before use
- Data trap: the column spx in scripts/research/round21/index_options/data/panel.parquet holds daily returns, not prices
- The FX cost in config/markets.yaml line 117 (majors: 1 bp slippage) is a placeholder. Quoted USDJPY spreads at 09:55 Tokyo averaged 0.25 to 0.6 bp in 2015-26 and up to 1.3 bp at 08:00
- The limit of 60 LSE calls a minute refused my first gold and silver downloads with error 429; a retry every 12 seconds got through

## flow_backup
- scripts/research/round22/crypto_new/veto.py line 5 and f5.py line 7: the resize lead of round 22 (+6.7, +7.2, +4.8) used the four-fact score with open interest for volume, picked in the same years. It does not hold with a yearly choice.
- scripts/research/round22/crypto_new/strict_final.py line 9: the first January choice (2024) learns from two months. It picked mostly facts with the opposite sign of the later ones, which is why the strict book lost 9% in 2024.
- data/cache/round11_positioning/bybit stops on 31 October 2026 (crypto_round11/positioning/fetch_bybit.py, STOP_MS), so scripts/research/round22/coin_books_2/data/bybit_ls.parquet is empty after it. 1 November to 24 December is now in round23/flow_backup/data/bybit_new.parquet; 21 shared days are identical.
- scripts/research/round22/review_coin_books_2/lib.py line 75 (roll_band): the half-year band pick for both lean accounts in one chose 0.4% three times out of five and cost it. One fixed band of 0.1% plans 0.5 points more at 1x and at 2x.
- The Binance half of the lean gets nothing from Binance's all-accounts ratio: leaving it out changes the book by +0.3 points a year (t 0.4).

## fda_small
- scripts/research/round22/results/next.md:170 and round22/wildcard/t12_fda.py: openFDA's sponsor_name is today's owner of the drug, not the owner on the approval day (COSETTE for a 2010 approval). Matching sponsor names to companies would put drugs into the wrong companies. Fixed here by searching the brand name in 8-Ks of the six days after approval.
- openFDA's published complete response letters before 2024 cover only drugs that were approved later, so they cannot serve as an event list.
- scripts/research/round19/us_factory/final.py runs its whole job when imported and overwrites its outputs. A script of mine imported a module called final and triggered it: returns_lockup_fade.csv came out identical to git, data/scorecard_trades.csv (not in git; named in round19/us_factory/final.py, round20/us_text/uses.py, round20/us_text/avoid.py and round22/review_us_books_2/ins1.py) was rewritten and could not be compared with the old one, and two new csv files it made were deleted.
- scripts/research/round22/nasdaq_small/lib22.py exports ME and W, so a star import silently redirects the importer's data folder. Four of my tables landed in round22/nasdaq_small/data for about ten minutes and were moved back.
- Borrow model scripts/research/round20/us_text/data/fee3.npy looks too dear for drug companies after bad news: for 26 names of the last half year it charges 8.9% at the event and 51% now, IBKR's list of 23 December says 7% on average and 0.6% at the median. Other shorts judged with it may be better than reported.
- Yahoo openings of drug stocks with a gap of 13%+ and no 8-K bounce by 3.3% on the first day (t 6.9) and fade by 3.7% when the gap is up. Part of that may be bad opening prints; I did not check it against minute data, so do not trade it.
- LSE Data had no minutes for at least 14 of 90 sampled drug names (404), mostly companies that are gone, so its history leaves out the dead.

## night_overlays
- scripts/research/round22/portfolio/mix22.py line 192 (forward): half of all coin crashes are joined to the 41 days from 20 February 2020, so a US book that happened to earn in March 2020 looks like crash insurance. The QQQ night book loses half of its planned gain (+1.5 to +0.7) when those weeks are set to zero.
- scripts/research/round23/portfolio/s_us.py line 29: the desk's returns are simulated with small companies at 100% margin (mg=1.), while base23.py used() counts the same lots at 50% for the day half. At 50% throughout, the desk makes 38.8% instead of 35.6% a year, worth +0.3 / +0.5 points in the plan.
- scripts/research/round23/portfolio/s_us.py: half of the hedge is spent on TWM but not taken from the cash that limits new lots. Cash after TWM is below zero on about 6% of evenings (11% at 50% margin) and no loan interest is charged. Small.

## flow_alarm
- Stop rules that close an account for good at 1.25 x the tested worst fall (halt_pct; paper_gap_2 names lean_okx.py:49, lean_all.py:48, gate_crowd.py:47, coin_ban.py:45, and flow_book.py:225 for the closing): in the six-book paths with coins at 2x and freed money in bills it adds -1.3 points when nothing dies against 0.0 for the fall alarm, and +0.8 against +1.6 at 10% deaths. In src/lemma/forwardtest/paper_rules.py, view() also marks the account as ended for good at fall_pct.
- The planned swing of Engine A differs between two tables: 28.1% in paper_gap_2/pass_drop.csv, 34.9% in the round 22 portfolio paths. The alarm's reading for Engine A depends on which one is used.
- paper_gap_2/pass_drop.csv grew from 68 to 77 accounts while this lab ran; the new accounts have no entry in paper_gap_2/accounts.py, so a script that loops over the table stops with a KeyError (crypto-coin-desk). This lab skips them.

## day_overlays
- Data and claim, round 22: Opening Auction Pairs, its review, and round 22's Nasdaq night form take only names on TODAY'S Nasdaq list (round22/review_ndx_stocks_in_play/panel.py:36 and cmp.py:10; round22/ndx_stocks_in_play/book3.py:5 and book4.py:4). 297 vanished companies are missing, 16% of the picks. With them the reviewed claim falls from 25.6% a year, Sharpe 1.44 to 21.9%, 1.21 (mean of five draws), worst day from -7.7% to -35.6%. Its report says the list does not flatter it.
- Account rule, round 23: portfolio/base23.py, function put_day (about line 78), sizes the day half as (1 - margin used)/30% with nothing kept free. With real daily losses the account is short of margin on 6 of 1,297 days in the steady and aggressive accounts and 158 in the moonshot account.
- My own mistake: day_overlays/fetch30.py used about 4 million LSE rows (estimate) against a share of 500,000. LSE charges the one-minute rows it reads (about 105,000 a fund-year), not the 8,000 half-hour rows it returns, and my stop counted the returned rows. LSE showed 12,397,687 of 12,500,000 used at 09:57; larger downloads fail for every lab, and possibly the app, until 08:00 local on 26 December. The lead was told at once and the script now refuses to run.
- BRIEF.md does not say that LSE charges source rows. Any lab that asks for 5, 15 or 30-minute bars will underestimate its use the same way.
