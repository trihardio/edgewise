---
kanban-plugin: basic
type: system
tags: [system, dev]
---

## Inbox
- [ ] Rassam decides: does Pip's own panel get a list of past questions too? The Desk has one (D-239). Moved here from an old handoff, 2026-12-25.
- [ ] Rassam decides: may `logs/test-runs/` be deleted? 275 made-up runs from one test, none of them his (D-239). Moved here from an old handoff, 2026-12-25.
- [ ] September 2027: add the IDX's closed days of 2028 to `ui/src/lib/hours.ts` once the exchange announces them (D-250). Without them the app calls the IDX open on holidays from 1 January 2028.
- [ ] Not yet searched for faults (D-250): most drawing tools, dragging handles, chart templates, layouts, alerts, and indicators other than EMA.
- [ ] 28 December, about 17:45 Jakarta: the two Nine IDX Books accounts of round 21 decide for the first time, for the open of 29 December. The exchange trades on both days. Moved here from an old handoff, 2026-12-25.
- [x] Better market predictions for IDX, crypto and world: where each is going over the next days, weeks, months and years. Asked by Rassam 2026-12-24; done, D-240: ranges and base rates from 1 day to 3 years; no direction edge found.
- [x] The same for the stock and coin analysis: better predictions over days, weeks, months and years. Asked by Rassam 2026-12-24; done, D-240.
- [x] Round 21, the next batch of strategy tests (`/round`). Asked by Rassam 2026-12-24; done the same day, D-241.
- [x] Taiwan sales on publication day: Rassam said yes to Anue's pages, with a check on every notice; done 2026-12-24, D-242.
- [x] Crypto strategy from the insider data (whales, exchange flows, smart money, holders), as lab `insider_crypto` of round 20. Asked by Rassam 2026-12-23; details in [[Handoff]].
- [x] Pop-up with a ding, 10 to 15 seconds, only for top events: "CPI in 10 minutes", "PPI in 10 minutes", something big in the insider data. Asked by Rassam 2026-12-23; details in [[Handoff]]. Built the same day (D-229), seen live before the PCE release.
- [ ] Show the 25 round 19 accounts in the app: `books` in `GET /api/forward-bot` (D-220), WIN and MOONSHOT apart; the redesign tab has the details
- [ ] 1 January 2027: confirm IDX's price limits in `config/markets.yaml`; redo the 2027 picks of Flow machine and the rotation books (commands in `scripts/research/round19/STATE.md`)
- [ ] 31 March 2027: refit the ML models (`wiring_ml/train.py 2027Q2`), or the ML book and Winner picker stop with an error; the same each quarter
- [ ] Round 19 faults still open: the 5% open-risk cap and the margin check are not enforced on the old paper account; the grades of NASDAQ Gap Drift and Harmonic rest on today's Nasdaq-100 list; Listing Decay Short's live age misses perp-only coins The cap and the margin check are not faults: Rassam took them off paper on 2026-11-29 (D-108), so they stay off unless he says otherwise.
- [x] Rassam's call: turn off the finance plugins `equity-research`, `earnings-reviewer`, `market-researcher` in this project (unused in its chats, loaded in each one). Then measure a new chat's starting tokens (D-213) Off 2026-12-24 on his word (D-235). A new chat's starting tokens are not measured yet.
- [ ] Rassam's call from the redesign (D-216): should the Research Analyst always run its full team? 8 of 12 saved answers skipped it; since 2026-12-22 it must say so. A full run costs more plan usage
- [x] Forward bot screen: the overdue message still says checks wait while the lid is shut (`ui/src/screener/ForwardBot.tsx`); since D-217 they wait only while the Mac sleeps or dark-wakes. Fix the sentence, then `make ui-build` Done 2026-12-24 (D-235).
- [x] Quant: the S&P 500 row (ES) shows no prices on 2026-12-22 while Nasdaq and Russell do; find out why 2026-12-24 (D-235): prices were back; one failed Yahoo call blanked the row for 15 minutes. It now asks twice and logs the reason. The failure of the 22nd itself left no trace.
- [ ] Rassam's calls left open by round 18 (D-215; trend on paper and the 1R target were settled in D-217): the IDX profit book F2 on paper, unpassed, after its share counts are fixed; the 4-hour-close stop logged as a shadow exit on the listing short; the two grading changes in `scripts/research/round18/audit/` (`drawdown.diff`, `mc_gate.diff`).
- [ ] Log and score the new price forecasts live (D-240): 1 day to 3 years, all markets, stocks and coins. Until then only the backtest says the ranges hold.
- [ ] Rassam's call left open by D-240: whether the older "Next week" and "Next day" panels go, now that Price forecast covers them with slightly different figures.
- [ ] Forecast log gaps (round 18): 146 of 507 hourly forecasts and 4 of 9 IHSG 08:45 calls were missed, so challengers take longer to judge. Probably the Mac asleep; not checked.
- [ ] Rassam's calls left open by round 17 (D-214; the lid rule was settled in D-217): the IDX calm breakout (A) on paper at 0.25% although it failed its drawdown limit (recommended: no); a place on a screen for the Crypto Flow Book and [[Crypto Trend Majors]] (both run with no screen today).
- [ ] IDX market dip, calm leader (B, round 17): independent review before any paper test. It passed 6 of 6 narrowly on 36 entry days, and with delisted stocks at 2x costs it loses 0.2% a trade. Start: `scripts/research/round17/idx_hit/report.md`.
- [ ] Rassam's calls left open by round 16 (D-207): NQ noise-band momentum on paper at 0.25% (fails 1 of 13 items); IDX C2-5 tight-pivot breakout on paper; a Rp 1 bn floor for the IDX bot; the 8 hourly IDX rules (fired entries lose, third read); unfired rows shown as "setting up, not a trade" and no Paper button on crypto watch-only rows; Forced-Flow Book sizing V32 after V36's paper record. [[2026-12-22 Strategies round 16]]
- [ ] [[Roadmap]] is stale (found 2026-12-22): its last update is 2026-11-23, and Phase 6 "Paper forward-testing; daily brief + weekly review" and the Phase 7 UI items are still unticked, though forward tests run (D-121) and the UI ships (D-134). CLAUDE.md tells every session to read it for the build order; bring it up to date or point it at this board, Rassam's call.
- [ ] Finish round 16 phase 2 on crypto: `scripts/research/round16/STATE.md` (review the five passes, freeze, one final read, the reviewer), then the strategy notes and `config/evidence.yaml` rows for noise-band momentum and Powell's 10 AM model
- [ ] Rassam's calls left open by round 15 (D-196): Sweep Reclaim mixed-only gate, Gap Drift 40-bar hold (basket drift), the paper-route kill rule (stops a true +0.06R edge 41% of the time by trade 60). Each has its exact line in D-196.
- [x] (fixed D-191: median of 50 seeded orders) `batch.demo_account` breaks same-day ties by symbol order: the IDX demo returns depend on the alphabet (round 14.5 A: +190% in symbol order, median +117% over 50 random orders, 5th-95th +46% to +220%). Fix: a random or rule-priority tie-break, or show the band.
- [x] The V36 option condor has no UI panel; `GET /api/forward-bot?market=crypto` → `options` carries it (D-190). Kept so (D-196): Rassam designs screens.
- [ ] The shared crypto symbol list lacks 23 coins (JUP, W, G, T …) since 2024, so they miss every point-in-time list (round 14.5 B).
- [x] **Round 13, Rassam's call (D-186, 2026-12-11): the 8 IDX hourly strategies.** All 8 fail on the 2020-2023 hourly bars they were never tuned on (6 lose money; ABCD and Squeeze are positive inside the noise), and the live scan has fired none of them since 2026-09-24 because `breadth(50) > 0.5` is shut. Options: (1) set all 8 to `rejected`, which leaves the IDX intraday scan with no strategy (recommended: the evidence is a clean out-of-sample fail); (2) keep them scanning behind the breadth gate as they are; (3) keep only ABCD and Squeeze. Nothing was changed.
  Decided 2026-12-11 (D-187), Rassam: "Keep them scanning". Option (2): no status change.
- [ ] IDX daily opens from Yahoo are wrong on 21-23% of stock-days (round 13, W5, recounted by the lead on 12 stocks): more than one tick away from the first traded minute; in 2021-11 to 2023-01 the engine recorded 8 buy-stop fills that never triggered and missed 19 of 115 that did. Every IDX daily backtest with an open or gap fill carries it. To do: measure the effect in R on v10, Alt v4 and Calm v5 over the minute-bar window (the trades are in `data/results/research/idx_round13/w5_minutes/`), then decide between a second daily source and a stated caveat.
- [ ] `engine.Costs.slip` reads the IDX tick band from the split-adjusted price, so a stock sits one band low before a split (BBCA before 2021). Measured about 0.01R a trade (round 13, W3 and W5). Needs raw prices in the engine; the Kaggle unadjusted daily set (2001-2023, not fetched) could supply them.
- [ ] WIKA and PTPP are missing from `universe_rows('idx_all')` and from the round 12 panel (round 13, W3); cause not checked.
- [ ] `data/results/research/round8/scout-idx-events/lq45_evaluations_2018plus.csv` lists 30-34 LQ45 members instead of 45 from 2021-07 (round 13, W3): the changes file built from it is unreliable after that date.
- [ ] Round 13 leftovers, each needs its own prereg: the closing-auction markdown reversal (the only gross edge found, +0.49% a trade before costs, smaller than fees plus a tick; needs proof that post-closing orders fill); the minute-bar holdout 2022-07 to 2023-01 is still unread (353 daily-strategy signals, 5,512 sub-hourly trades).
- [ ] Crypto round 11, three open calls (D-177, 2026-12-08; nothing was changed). (1) Delisting short risk 0.5% → 0.25% until its forward test passes: at 0.5% the 95th-percentile drawdown with the edge halved is 30.1%, at 0.25% 16.3% (recommended). (2) Forward bot takes every Listing Decay Short signal at a flat 1%, outside the picker and the size tiers, so the forward test measures the rule that was tested; today it picks at most 60% and sizes 0.3 to 1% (recommended). (3) Open risk on paper: the listing short at 1% ran up to 19% of equity at risk; keep the paper exemption (D-108) knowing that, or cap at `risk.yaml`'s 5% (then a third of the trades are skipped). Note: [[2026-12-08 Crypto strategies round 11]].
  Update 2026-12-10 (D-182, Rassam asleep, recommended options): calls (1) and (2) applied (`bot.RISK_CAP`, `bot.FLAT`). Call (3) still open.
- [ ] Delisting short, forward test too slow (Rassam, 2026-12-07: "way too long" on 30 trades ≈ half a year; Binance gives about 58 delisting trades a year). Three options offered, no answer yet: (1) add Bybit and OKX delisting notices, measured on history first, feeds not yet checked (recommended); (2) a lower trade gate for this strategy; (3) Monitoring Tags back in (0R on 76 held-out trades). Nothing changed. Also open: cancel the 19 pending intraday limit orders or let them lapse (D-175).
  Update 2026-12-10 (D-184): option (1) measured: Bybit and OKX notices, 159 trades, +0.41R, t 1.47, −0.10R without the best 5 days, −0.25R in 2026: fails, so it does not shorten the test. Options (2) and (3) still Rassam's.
- [x] UI polish follow-up, cut off (found by the closed-tab sweep, 2026-12-06): the tab that wrote D-156 closed on
  2026-12-05 03:21 with three follow-up agents still running, so nobody reviewed their work. Two of group B's edits are
  in the tree unreviewed: `ui/src/views/news.css` (the headline summary floats over the row below on hover) and
  `ui/src/views/quant.css` (the side card is as tall as its content). The list they were given, not confirmed fixed:
  empty space in the Brief's scorecard card and the Crypto brief, pick-card charts ending at different heights,
  overlapping chart labels, the sparse Key levels table, the Forward bot cutting its last line, the tile label wrapping
  at 1280; tall empty panels and the cut-off strategy name in the Tester, Plan's column balance, overlapping map
  labels, the Calendar's empty "Next release" box, the Markets trade-plans empty state; the Indicator, Volume Profile
  and Delta Flow dialogs animating closed without undoing accepted settings, the chart top bar at 1100px, the watchlist
  row hidden under its header.
  Done 2026-12-10 (D-185): both CSS edits reviewed and kept; every listed item fixed or checked fine in a browser. Left as designed: the IDX brief's right column stretching to the left one's height.

- [ ] Crypto R:R rule reads the scan's linked batch job: [[Crypto Crash Rebound]] is judged on 39 trades (job
  `bc100ac2f1e2`, grade D, capped at D), not on its 277-trade round 2 holdout (grade C). Check whether that holdout
  has timed trades and which job the scan should use; not investigated yet (D-110)
  Update 2026-11-29, after D-119: v2 is live (grade C, job `5966d3e9c03e`) and still has 39 trades: 14 reached 1R, 7
  reached 2R, 2 reached 3R. It is judged at 1R and capped at D. Its 30% partial at 1.5R and its stop locks raise the
  result of some misses, so its break-even (2.1% at 2R) is too lenient; the 10-hit minimum is what fails it.
  Donchian v1, v3 and Squeeze Breakout still read the same saved jobs as in D-110: re-measure them once those are re-run
  Update 2026-12-04 (D-150): v2 is paused (retired), so no live crypto strategy uses this rule now; watch-only rows are
  capped at D anyway. On hold until a crypto strategy is live again.
- [x] Breaker blocks detector (order blocks done: `in_ob_bull/bear` in `ta/zones.py`): `breaker_bull/bear`, 2026-12-10 (D-185)
- [x] Volume-profile VAH/VAL (POC exists): `vah`/`val`, 2026-12-10 (D-185)
- [ ] True delta/CVD from crypto trade data
- [ ] Hurst / half-life / cointegration for pairs (Hurst and half-life done as DSL functions 2026-12-10, D-185; cointegration open)
- [x] Drawing style dialog: colour, width and text size cannot be changed after drawing; fib trend extension is not drawn (D-026). 2026-12-10 (D-185): the dialog works and the extension is drawn; the fib family's colour button and the extension's dash were the real gaps, fixed
- [ ] **Pump-and-dump profit mode (Rassam, 2026-11-25: "I will be doing that later")**: a third batch filter mode "pumps only" (entries only while `pumps.pump_expr` is true, or only stocks `pump_review.json` calls manipulated) and a strategy that rides or fades pumps, with IDX limit locks (ARA/ARB) modelled on exit. Build on `src/lemma/backtest/pumps.py`; do not remove the rule or the review file (D-048). Round 1 (D-155, 2026-12-05): 7 ideas (whale ratios, listing and delisting news, IDX ignition and post-dump bounce), no finalist; "pumps only" mode not built because no strategy needs it
- [ ] Home watchlists: IDX rows between INET and MDKA (and any after WIFI) were off screen in Rassam's Stockbit screenshots; the US list is still the placeholder (D-023)


## Next
- [ ] Next rounds: a proposed map with a theme for rounds 23 to 26: [[2026-12-25 Map of the next rounds]]. Its six habits are in the `round` skill (D-251); the themes are not approved yet
- [ ] Build the Report Vote Book (IDX, round 21) before the March 2027 reports.
- [ ] Round 23 (D-252): read `scripts/research/round23/results/next.md` before planning round 24; `dropped.md` beside it holds what failed.
- [x] Round 23: The Whole Plan adds up the six core accounts on paper (read only, D-252). Still open: one account that really trades all six together, which would also test evening-out and top-ups.
- [ ] Round 23, before any real money: ask the broker for the margin on ten current small-company picks; at 100% the plan loses 0.1 to 0.7 points a year. Keep 8% of the US money free of margin.
- [ ] Round 23: cut the paper menu to about 30 accounts, one per bet. Choosing one book per bet from the past made 2.6 points a year more at equal swings; the twins go first (`scripts/research/round23/one_account/`). Rassam decides.
- [ ] Round 23: build the daily idx.id report reader for the weak-earnings warning before the March 2027 filing season; it could replace the planned Report Vote Book.
- [ ] Round 23: run the frozen US Desk rule once on October to December 2026 when the SEC publishes that quarter (expected January 2027).
- [ ] Round 23: any IDX rights issue on weak days lost 18% in 60 sessions (56 cases, t -5.2). Test it as a do-not-hold mark from the first notice.
- [ ] Round 22, long shots not built (D-247): Strongest Few (Nasdaq, needs no ranking before 126 sessions of the same company), IDX Opening Range Break v4 (needs a change in the rule engine), Report Day and Report Week, Overlooked Results hedged, China Commodity Ranks, TruEV Early Bird, Neural Three on five weekdays. Numbers in [[2026-12-25 Strategies round 22]].
- [x] Done in round 23 (Coin Desk). Round 22, first lead for the next round: put **both lean accounts in one account** on paper. The reviewer let it hold at 59.0% a year, Sharpe 2.65, worst fall 13.0% (moonshot size). Inside the portfolio at double size it added about 0.5 points a year, and Lean All Exchanges, which is on paper, took off about 0.5 (`scripts/research/round22/portfolio/report.md`).
- [x] Round 22: read `scripts/research/round22/results/next.md` before planning round 23: 127 ideas the labs and reviewers left untested. `dropped.md` beside it holds the 239 that failed.
- [ ] Round 22: the Opening and Overnight Auction Pairs and the Echo Book need pre-market prices and real auction fills every morning; no free source was found.
- [x] Done in round 23 (Coin Desk trades with a cost-sized gap). Round 22: Big Money Lean trades every coin to its exact target each day. A band the size of the costs turned 29.5% a year into 40.6% at doubled costs (`flow_book.trade_to`); test it on a copy beside the live account.
- [ ] Round 22: Unlock Jump Short as the average of its 80 versions made 16.0% a year against 8.2% for the January pick, not proven (t 1.5). A copy beside the live account would settle it.
- [ ] Round 22: `flow_book.MIN_COINS` lets a day trade with up to 5% of the coins unread; on 23 December that cost about $28. Retry the missing coins before trading.
- [ ] 31 March 2027, with the ML refit: train Filing Drift again on the table with the dead companies in and without the input `m_turn` (`scripts/research/round22/review_us_dead/build.py`, `fit.py`). The live code still uses round 20's models.
- [ ] Have someone rebuild the simple-form figures of the Filing Drift accounts (`scripts/research/round22/wire_filing_drift_fresh.py`); they come from their builder alone.
- [ ] Dated, round 22: 16 March 2027 new list of commodity picks (`wire_commodity_picks.py`); 1 July 2027 band of Lean All Exchanges (`wire_lean_all.py`), or it stops; January 2028 new picks for Nasdaq Day Book, Coin Pick Book, Gate Crowd Book, IDX Vote Book sooner and the IDX pick order; each January the price floors (`wire_price_floors.py`).
- [x] The hourly holding limits of D-064 stay, Rassam's answer (D-248), 2026-12-25. Without them Opening Range Break v3 made +0.49R a trade against +0.17R, on 60 trades.
- [x] The 31 old journal picks keep their old scores and stay out of the averages (D-248), 2026-12-25
- [x] Dead IDX companies in the research price table (2026-12-25, round 22): the table already held those that died from 2020 on; round 21's check was wrong. The hole was before 2020: 115 of 130 missing companies are filled in. The IDX books hardly change.
- [ ] Big Money Lean: find a replacement for Binance's all-accounts long/short ratio, which stopped behaving normally in mid 2025.
- [ ] Rassam: run `scripts/rename_folder.sh` in Terminal with every Claude tab, VS Code and the desktop app closed (project folder Edgewise to Lemma). Tested on copies only; run `make map` afterwards.
- [ ] Rassam's call: delete `~/edgewise-undo-2026-12-23` (81 MB, the only undo copy from before the code was renamed)? Asked 2026-12-24, no answer yet.
- [ ] After the release: check the walkthrough and the storage move (`desktop/home.js`) in an installed app on Mac and Windows, and the page crawler in one live paid run. The faster crawler was released on 2026-12-24 (`5b27cc9`).
- [ ] Rerun the saved IDX batch jobs that grade the live scan's strategies (v10, Alt v4, Calm v5 and the rest) with one tick of slippage, so the Screener's grades match the engine since D-182 (about 0.09R a trade less; five of six still pass in round 12)
- [ ] Watch B1, the early exit on crypto swing plans (D-182): it runs on paper with its gate not passed; read its closed trades against the same plans' stop-and-target result once there are 30
- [ ] API open files (D-185): the limit is 4096 now, but pipes and sockets grew all day before 2026-12-10; count the worker's pipes, sockets and yfinance handles after a day up and find the cause if they climb
- [ ] Brief challengers in shadow (D-183): the 08:45 IHSG log needs the Mac awake from about 08:20 to 09:00; a challenger promotes itself only after 120 live calls (720 a side hourly) and a Holm-corrected McNemar win; reopen the hourly refit early if its hit rate is under 50% at 720 live calls
- [ ] IDX 2026 entries lose on all six IDX strategies (12-28% wins, −0.09R to −0.60R a trade, round 12, D-182): look again with the forward test's own trades before any change
- [ ] Breadth table: no `above50` reading on up to 30% of a year's sessions in 2009-2018, which blocks Squeeze and Turtle entries on those days (round 12, D-182); rebuild needs Rassam's go
- [ ] `risk.yaml` keys read nowhere (`correlation.cluster_threshold`, `position.require_stop`) and `risk._config()` cached until a restart (D-185): wire them or drop them, Rassam's call
- [x] Bot call path for `quant.garch`, `quant.pca`, `quant.correlation`, `quant.crossvenue` (found 2026-12-06, D-170): `python -m lemma quant …` built 2026-12-10 (D-185); the paid `make agent` check is still Rassam's go.
  bots see them in their tool list but no command they are told about runs them (the `lse.*` tools have
  `python -m lemma lse …`). Give them a `python -m lemma` command, then a paid `make agent` check on Rassam's go.
- [ ] Buy stops, left after D-171: check 1-minute and 5-minute bars on the next IDX holiday (2026-12-25; NASDAQ's
  Thanksgiving had none); watch Monday 2026-12-07 for the first live fill; look at the "buy stop" label and the Paper
  message in the app (built and typed, not seen in a browser); fix `broker._session` for US daily bars before buy stops
  go beyond IDX. (`broker._session` for daily bars fixed 2026-12-10, D-182.)
- [ ] Refit the crypto hourly forecast in January 2027, then every quarter (steps at the top of
  `scripts/research/crypto_hourly_study.py`; D-132).
- [ ] Forward-test [[IDX Foreign Accumulation]] on paper once `breadth(50)` is back above 40%; re-run the two foreign-flow studies after another year of exchange data
- [ ] Foreign distribution (20-session net selling of 5%+ of traded value) looked much worse on one-year-high entries in both samples but on 6 and 8 trades: revisit when there are 30+
- [ ] Backfill IDX closing bid/offer for the 1,201 stored sessions (~40 min of requests; awaiting Rassam's go and his review of `www.idx.id` terms) (D-051)
- [ ] Three black crows as an exit or stay-out flag: the one candle effect that repeated in both half-periods on IDX daily (D-042). Needs a strategy YAML and a backtest with costs before any use (awaiting Rassam's go)
- [ ] Chart-pattern detectors (double top/bottom, head and shoulders, rectangle) from the Lo, Mamaysky and Wang definitions in [[Chart Patterns]]; check the inequalities against the paper's PDF first (awaiting Rassam's go)
- [ ] CreepyStocks Part II (patterns) and the "DOW" module were not given; [[Chart Patterns]] and [[Dow Theory]] are from outside sources until they are
- [ ] IDX brief: forward-test for 30 sessions; the scorecard's Forward test block fills by itself once briefs are written before the next open (D-038)
- [ ] IDX brief: Rassam to review the `www.idx.id` data source (undocumented endpoints, terms not checked) (D-038)
- [ ] IDX brief: decide whether to pay for broker-summary or order-book data, the ingredient the deck uses and the backtest could not test (D-038)
- [ ] IDX brief: intraday entries other than the open need live intraday data; not built (D-038)
- [ ] Stock analysis: decide on broker-level data (order book, broker summary per stock, HAKA/HAKI): a broker login or paid feed, or keep "not available" (D-061)
- [ ] Strategy Lab: first paid run with the Build panel's new form (start from a strategy, replace or new, ticked runs) to confirm the prompt (D-073)
- [ ] First Screener bot run on the subscription: reviewer, hunter, evidence, Opus final call (paid, awaiting go) (D-033)
- [ ] Full IDX universe list (free source) for the hunt; today LQ45 + watchlist (D-033)

- [ ] Research pack: confirm the Desk prefetch (wired in D-031) on a real run; add 70% / 90% cost bands if Rassam wants them (D-032)
- [ ] Chart: Rassam's favourite intervals (1m…W, needs backend timeframes) (awaiting go; the floating favourites bar and the missing drawing tools are done, D-026)
- [ ] Import Rassam's 2 TradingView watchlists (Bybit perps, forex need loader support)
- [x] One real Desk run to check bots fill the chart block and to watch the live view on a real stream (done 2026-12-23 with the News Desk, 44 s; D-016, D-027, D-231)
- [ ] Desk: plain words instead of raw code in the text beside the picture, for every kind of step (with the tab "Creating a public GitHub repo", after its release; details in [[Handoff]])
- [ ] Strategies: Rassam's real Binance fee tier, spot vs perps, then model funding before more tests; retire SR Flip + Silver Bullet? (awaiting Rassam, D-017)
- [x] IDX ARA/ARB bands expire 2026-12-31: set BEI's symmetric 2027 bands in `config/markets.yaml` (done 2026-12-10, D-185, provisional)
- [ ] Before 2027-01-01: check whether BEI extended the 7% ARB (Kep-00158/BEI/10-2026 said it would evaluate); if so, edit `auto_rejection.next` in `config/markets.yaml` (D-185)
- [ ] Premarket gappers: catalyst source Benzinga → Google News RSS (awaiting Rassam)

- [ ] Phase 1: data layer hardening (cache to parquet, data-quality checks, IDX corporate actions)
- [ ] First real strategy from Rassam via /new-strategy


- [ ] TradingView: SOL (2 Fibs) and TAO (3 Fibs) may overlap but the API gives no coordinates for them; LINK, ZEC, LTC, SUI, HYPE, ADA, DOGE not scanned (awaiting Rassam's go to delete the older Fibs)
## Doing
- [ ] **App downloads, Mac and Windows** (asked 2026-12-16, D-203): built. The Mac arm64 zip was tested on this Mac.
  Open: run the Windows zip on a real Windows PC (setup, API, Theo, Claude sign-in) and an Intel Mac. A cold first launch on an Apple-chip Mac was checked on 2026-12-23 (D-230).
- [x] **Lemma agent "Theo"** (asked 2026-12-16, D-202): built and tested live twice. The button at the bottom right of
  every screen, bot `agents/lemma`, tool `app.read` (`python -m lemma app PATH`). The second run used the app's
  close as its base and read the macro screen. Open: Theo on the Chart screen and at small window sizes is not
  checked in a browser.
- [x] Verify Shift-drag on the long/short position (D-115): save a box first, drag its body diagonally, and check that
  entry, stop and targets stay while the box's time moves. Check its handles too, then rerun the UI tests.
  Done 2026-12-10 (D-185): seen in a browser, 820/745/1215 kept while the times moved.
- [ ] Chart TradingView parity, asked 2026-11-28 (D-095), still open: the ALII long-position box cannot be selected,
  edited or removed (box is the plan draft `plans[sym]` + `boxes[sym]`; hit test and delete path read fine, cause not
  found yet); FVG label text sits on the box's top line; parallel channel's bottom-right handle is drawn off the line
  end; (long/short position look done, D-096); chart Settings dialog with all TradingView tabs (Symbol, Status line, Scales and
  lines, Canvas, Trading, Alerts, Events) where each switch works; Trendline dialog tabs (Style: line ends, Extend,
  Middle point, Price labels, Stats, Stats position, Always show stats; Text; Coordinates; Visibility).
  Update 2026-12-10 (D-185): the ALII box is fixed (a TradingView-copied position was painted but was never a drawing), the FVG label was already above thin boxes, the channel's handle sits on the lower rail. Left: the Settings dialog tabs and the Trendline dialog tabs.
- [x] Company documents reader reads the LK (D-147), left unfinished by a closed tab: update
  `tests/test_company_docs.py` (4 of 16 fail: two call the removed `_annual`, two count sources without the LK), run
  one live LK read, then decide on committing the untracked `company_docs.py`.
  Done 2026-12-10 (D-185): the tests already passed at HEAD and the file is committed; the live read crashed on damaged cache files, fixed, then read 14 documents of IDX:BBRI.



## Done
- [x] Round 23 (2026-12-25, D-252): 16 labs, 26 claims reviewed; nine paper accounts and The Whole Plan; pass and drop lines on every account; weak-earnings warning for IDX stocks. [[2026-12-25 Strategies round 23]]
- [x] 2026-12-25: Bar replay starts wherever you press, also on a drawn line or with a drawing tool chosen (D-250)
- [x] Videos of every loading and waiting animation, 2026-12-25: seven clips and one with all of them (3.5 minutes), in `Lemma animations` in Rassam's Movies folder, not in the repo. Filmed from the real components on a separate page; no app file changed
- [x] Every strategy in a drop-down with a search box, a picture while the scan runs, and the faults two hunts through every screen and two reviews found (D-250), 2026-12-25: gold and USDJPY sizes in Plan, decimal commas, replay that showed the future, market holidays, tested strategies called untested, run times in the Desk history
- [x] The World week's thesis writes itself, the mic hears tickers and shows the words live, the neural core moves (D-249), 2026-12-25. Open: his own voice, the desktop app, Windows
- [x] Round 22 (D-247), 2026-12-25: ten new paper accounts, repairs to the ones that ran, new order of IDX and coin picks, price floors, commodity picks, do-not-hold warning on 239 US companies: [[2026-12-25 Strategies round 22]]
- [x] New downloads for Mac and Windows, `v2026.12.25`, 2026-12-25: round 22 and D-248 are in them. Looked inside all three: no account name, no private files. Not installed, and not tried on a Windows PC. Mac's `unzip` stops on `Itô's Lemma.md` in the Windows zip; the zip itself is sound
- [x] The five downloads that held the Mac account name are deleted from GitHub (D-248), 2026-12-25
- [x] New downloads for Mac and Windows, `v2026.12.24.1`, 2026-12-24: round 21, D-245 and D-246 are in them
- [x] Guards against the faults of D-245, and the Mac account name out of the public repo (D-246), 2026-12-24: tests on GitHub before every update, `make app-check`, private paths refused
- [x] Winter Shield and Snapback Shield no longer stop on whole-number volumes (D-246), 2026-12-24
- [x] App polish and bug fixes (D-245), 2026-12-24: tabs that did not load (seven causes), runs that survive a page reload, Practice account from up to 89.8 s to about 3 s, two wrong figures, every screen checked at two window sizes
- [x] Leveraged Engine A and B no longer stop on a lost bitcoin day (D-243), 2026-12-24: Binance fills it, and A does not wait for bitcoin
- [x] Rassam: keep reading Binance `bapi` and Yahoo `query1` (D-243), 2026-12-24
- [x] Downloads for `v2026.12.24` are public, 2026-12-24: two Mac builds and Windows, all three links answer. Built before round 21, so its accounts and the D-243 fix are not in them; nobody has installed them yet
- [x] Round 21 (D-241), 2026-12-24: 27 claims, 22 held, 5 weaker; fourteen new paper accounts, each with a card in the Strategy Tester
- [x] Price forecast from 1 day to 3 years on the IDX, Crypto and World briefs and in Stock and Coin analysis (D-240), 2026-12-24: ranges that held about as promised, how often it rose before, no direction edge
- [x] Desk bots as low-polygon people in a log cabin, a picture for every long wait, a microphone for Pip, a better Brain Atlas (D-237, D-238), 2026-12-24
- [x] History of the questions to the Desk bots (D-239), 2026-12-24: "Your questions" on the Desk, by day, with search; each opens with its answer. Questions to Pip and from other screens are in it. Asked by Rassam the same day.
- [x] Desk tab redrawn: the team in a row, one box under it, steps from left to right, the whole team on the map (D-235), 2026-12-24
- [x] New people can find their way (D-236, 2026-12-24): a walkthrough over all 13 screens, Pip answers "where is ...?" and opens it, the coin can be changed on Plan, a trade can be spoken, Brief tabs regrouped, a page crawler while a bot reads, and Edgewise is Lemma everywhere, GitHub included.
- [x] Round 20 finished (D-234), 2026-12-24: eighteen strategies on paper and in the Strategy Tester, two of them from the insider data (Big Money Lean, Team & Fund Exit). Three weak spots in shared paper code fixed. The Physical book stays off: Rassam skipped its api.data.gov key.
- [x] Seven round 20 strategies on paper and in the Strategy Tester (D-233), 2026-12-23. Two old faults that could have moved paper accounts are fixed. Open: the round itself is still running
- [x] A moving stage while a Desk bot works: spider web, book, brain, columns, quill, helpers (D-231), 2026-12-23. One real News Desk run watched on it; it also drew the answer's chart
- [x] Dictated prompts and skills (D-225), 2026-12-23: a short read-back of long prompts, Claude picks skills by itself, new `/round` and `/progress`. Neither skill has run yet
- [x] Second round on the red look (D-222), 2026-12-23: less red, a gutter inside panels, Theo is now Pip with a freely resizable panel, brief gaps filled, a research file for every IDX stock
- [x] Talk to the Desk's bots, screens that open from the last saved answer, and the waiting picture (D-227), 2026-12-23. Open: try the mic in the desktop app and on Windows
- [x] The downloaded app updates itself (D-223), 2026-12-23: a 15 MB archive on every push to main, asked for at launch. `v2026.12.23` is the first zip with the updater. The repo is public since 2026-12-23, and the update check works without a login (D-230)
- [x] Red terminal look, thinking bots on Opus 5.6, fast Strategy Tester (D-219), 2026-12-22, released in `80eddfa`: command line, function strip, hero drawn from live watchlist prices, tiled panes; 19 bots and subagents moved to Opus; strategy list, grades and batch history kept in memory (`core/memo.py`)
- [x] Round 19 (D-220, D-221), 2026-12-22 to 23: [[2026-12-22 Strategies round 19]]. 25 strategies on paper, the 20 old IDX near misses closed at the open of 23 December, Polymarket price history repaired, bot prompts and memory back without the old strategy limits
- [x] UI redesign and bot thinking (D-216), 2026-12-22: graphite look, new opening, four menus, Today, Explain mode with a glossary, a Desk that starts from a question, sharper prompts for all 12 bots. Rules: `ui/DESIGN.md`
- [x] Project memory (D-213), 2026-12-22: [[Start Here]] and `lemma recall`, so a new chat reads one page and searches the rest; "saveall" now refreshes every outdated MD
- [x] Trigger word "saveall" (D-210), 2026-12-22: obvault plus an entry in [[Handoff]], for when Rassam closes a tab; `CLAUDE.md` tells new tabs to read it
- [x] Round 17 (D-208, D-209, D-211, D-212, D-214), 2026-12-22: started from the live ledger, not from chart rules. [[Crypto Flow Book]] passes its unseen read and runs on paper; both bots trade only strategies that passed; limit plans and near-misses are off, 14 leftover orders cancelled. Win rates above 65%: IDX A 69.2% and B 67.5%, both losing outside 2021 and 2025. Hedged pairs: the crash-gap inventory passes but is small; funding carry, hot funding and both funding-gap books fail. [[2026-12-22 Strategies round 17]]
- [x] Round 16 (D-206, D-207), 2026-12-22: route C. IDX red traced to the near-miss route and switched off; NQ/ES, crypto and IDX labs (89 versions) pass nothing; five passes at a 5% bar on NQ (0 and 1 of 5); every-coin panel built (Binance 682, Bybit-only 174); [[IDX research ledger]] written

- [x] Graphify MCP connected (D-200), 2026-12-13: hosted code graph at user scope, signed in, GitHub app on trihardio; lemma and lectern indexed, flow indexing. Rassam's rule: every window reads the vault and Graphify (`~/.claude/CLAUDE.md`, repo `CLAUDE.md` step 5). In SECURITY.md (always-on about 640 tokens).
- [x] LIT NQ on paper (D-198), 2026-12-13: the NQ stack of [[LIT AMD Inducement]] runs as an unpassed paper-route test (0.25% of the commodity paper account, kill at −5R or 30 trades under 0R) from `forwardtest/lit_nq.py`. The research rule is copied unchanged. Each New York session is judged the evening after on LSE Data 1m (the backtest's source; Yahoo NQ=F matched it to the tick on 36% of bars). A day-by-day replay of 2017-26 gives round 3's 74 + 75 trades exactly; 37 tests. First session Monday 2026-12-14; API `GET /api/forward-bot` → `lit_nq`, no UI panel.
- [x] LIT AMD inducement (D-197), 2026-12-13: restnnn's TikTok strategy codified (PREREG hashed) and tested on NQ, ES-SMT, four forex majors (LSE Data 1m 2017-26, new to the project) and BTC/ETH, alts and memecoins; 80 versions, 1 Opus reviewer (8 fixes, no lookahead). All 30 literal versions lose on design (about 0R before costs); the NQ stack (F-BOS, NY AM, POI, break-even, cost cap) made +0.164R on 2023-26 validation, 4 of 4 years, but fails 2 of 13 paper-route items, so not on paper. [[2026-12-13 LIT AMD research]]
- [x] IDX forward bot on every IHSG stock (D-193), 2026-12-13: one scan for the bot, the Screener IDX tab and the Brief picks covers every stock that traded in the last 20 sessions (843 per kind on the 11 Dec bars), swing and intraday; stocks with no trade on their last bar are skipped; every fired IDX row is kept past the 60-row cap. The bot takes every setup (Haiku only rates confidence, unrated = low size) and buys the Brief's near-misses at market at the low size, labelled untested and judged apart in the brief (no Improve request, out of the paper-route record). Dry run 11 Dec: 0 fired (bear regime gate, D-190), 19 near-misses.
- [x] Fed policy rates in Quant → Macro (D-189), 2026-12-12: target range, EFFR, SOFR, SOFR−EFFR funding gap, priced Fed move (1-year bill − EFFR; direction of the next year's EFFR change right 85.6% when it priced ≥0.25 pts, 2001-2025, overlapping weeks). Context only, no return link tested. Note [[Fed Policy Rates and Funding]], read by rates-fx.
- [x] Round 15 (D-195, D-196), 2026-12-13: crypto low-timeframe strategies and every existing strategy, five agents (3 Opus 5.5, 2 Sonnet 5.5), 154 versions; none passes the paper-route rule (new signals beat random but carry less gross edge than costs). Shipped: the delisting short enters at its tested time and outside the picker, notices match the contract they name, watch-only notes show measured numbers, and Claude's own [[Crypto Forced-Flow Book]] (+45.4% 2024-07..2026-10 under the 5% open-risk cap). [[2026-12-13 Strategies round 15]] Later the same day: `lead_book/book.py` also writes the no-cap Monte Carlo rows to `book.json` (`uncapped.r1.mc`, `uncapped.r2.mc`; no cap 2x +62.4% median, chance of a loss 2.9%), and the book note carries the no-cap 2x row the backtest report already had.
- [x] Rounds 14 and 14.5 (D-190), 2026-12-13: round 14 (D-188) found cash is the IDX bear book, the BTC SMA200 label lags, and V36 (weekly BTC/ETH iron condor when DVOL is rich) passes the paper route. Round 14.5 (2 Opus 5.5, 2 Sonnet 5.5) wired four measured changes: `regime("idx") > 0` on the 7 IDX daily rules; no crypto swing limit longs while BTC is >15% under its close 30 days ago; V36 on paper (`forwardtest/options.py`); [[IDX Recovery Leaders]] on paper. Note [[2026-12-13 Strategies rounds 14 and 14.5]].
- [x] Round 13 (D-186), 2026-12-11: five agents (1 Sonnet 5.5, 4 Opus 5.5) on Rassam's ask for higher R:R, lower entries, intraday picks and a high win rate, IDX and crypto. Nothing passed and no strategy file changed. The 8 IDX hourly strategies fail on 2020-2023 hourly bars from a new free data set (Kaggle `muamkh/ihsgstockdata`, hourly and 1-minute). Fixed: `prior_period()` (empty on Mondays and after holidays; prior week read the week before last) and `anchored_vwap()` (empty on a zero-volume first bar), with tests that fail on the old code. Note [[2026-12-11 Strategies round 13]]; open items are in the Inbox.
- [x] Round 12 overnight (D-182 to D-185, 2026-12-10, Rassam: "improve all of the models ... make forward bot be able to close early without having to hit SL ... improve idx and crypto prediction on brief ... improve the rest of the app", then "i want it to have a lot and huge changes"). Six agents. Early-exit layer for both bots (`forwardtest/early.py`): no rule passed, B1 runs on crypto swing plans as an unpassed paper test; D-177 calls 1-2 applied; protect-guard and daily-session fixes. IDX round 12 (meta-labeling built, exits, two new families): nothing passed; IDX backtests now charge one tick of slippage. Crypto round 12: nothing passed; the paper limit-plan profit was one crash week, D-175 stands. Brief: conformal bands live (hourly coverage 72.4% → 79.4%), challengers in shadow with an automatic promotion rule, calibrated chances, January refit kept. App: 2027 ARA/ARB (provisional), quant CLI, VAH/VAL, breakers, Hurst and half-life, a stale-cache bug, the ALII box and a dozen UI fixes, the API's file limit raised after it ran out, tests kept out of live logs.
- [x] One double-click starts Lemma (D-181, 2026-12-09, Rassam: "anyone can launch the app immediately, and when launched it auto 'make api' from their computer and claude login"). `Lemma.command` → `scripts/launch.sh`: asks before installing missing tools, signs in to Claude, builds `.venv`, UI and Mac app only when missing or stale, opens the app. The Mac app runs `make api` (:8000, reuses a running one) instead of its own :47615 backend and offers "Sign in to Claude" when signed out. Tested on a fresh clone (port 8765 in that copy). Left: install branches, the sign-in dialog on screen, an Intel Mac.
- [x] World week: "This week so far" (D-180, 2026-12-09, Rassam: "make option for brief so far"). Week picker option, `week.so_far()`, `GET /api/brief/week?sofar=1`; finished bars only; last Friday's calls with their moves so far. Left: CLI flag, World Desk bots.
- [x] IDX and crypto brief backtest (D-179, 2026-12-09, Rassam: "backtest idx and crypto brief ... predicts tomorrow"). IHSG 08:45 call 61.3% with Asia's opening gaps against 59.1% (one pre-registered test, caveats in the entry); 16:30 no edge. Crypto next-day forecast: ranges hold 78% to 80%, direction fails, page shows "No measured edge". Left: a live morning with the opens in, the pick simulator on Screener picks.
- [x] Crypto round 11 (D-177, 2026-12-08, Rassam: "do another round ... strategize better and take different steps than before ... find a workaround"). Five families from the payer, not the chart: Korean notices, listing structure, positioning (new open interest and long/short data), baskets (funding-tilt holdout, dilution book), size and book. 43 pre-declared versions, 4 holdout looks, none passes; no strategy or bot setting changed. Measured: the listing short's supported size is 1% (the note's -5.6% drawdown skipped 80 of 239 trades; every signal gives -14.1%); the forward test has not yet traded it (no Binance spot listing from 2026-10-29 to 2026-12-02; MON in window from 2026-12-12). Fixed: `listing_age()` now sees 1000SATS, 1000CAT, 1000CHEEMS, 1MBABYDOGE. New notes: [[2026-12-08 Crypto strategies round 11]], [[2026-12-08 Crypto round 11 design and holdout]], [[Crypto research ledger]] (start every crypto round there); wired to the edge critic and the forward tester. `make test` 1,850 passed, `make check` 0 errors.
- [x] IDX brief missed a day (D-178, 2026-12-08, Rassam: "the idx brief for 7 dec is not here?"). The auto-build ran only 16:35 to 21:00 Jakarta on the same day and the Mac slept from about 16:00 on 7 Dec to 00:48 on 8 Dec. `brief/daily.py` now also builds the newest finished session once when its brief is missing (`_owed`, test in `tests/test_brief.py`). The 7 Dec brief was built by that path after `make api-reload`.
- [x] Brief → World week (D-176, 2026-12-08, Rassam: "this week on world markets ... full on thesis"). Coded report for 55 markets (`brief/week.py`, `GET /api/brief/week`, `python -m lemma week`), page `ui/src/brief/WorldWeek.tsx`, bot `world` + workflow `world-week` writing `vault/30-Research/World Week/`. Next-week direction measured: no edge in 17 of 19 markets, the 80% range holds ([[2026-12-08 Weekly direction model]]). First thesis 2026-W49 written in-session. Open: run the workflow through `make agent` (cross-bot runtime not built), score the W49 calls after 11 Dec.
- [x] Forward bot: intraday limit plans off, swing kept (D-175, 2026-12-07, Rassam: "stop the intraday limit plans"). `forward_bot.limit_offer` now takes a number for each kind.
- [x] Crypto round 10 (D-174, 2026-12-07, Rassam: "rethink and restrategize everything ... experiment with everything"). 164 pre-declared versions in four families (event shorts, the bot's limit plans, weekly baskets, untested entries and exits on the existing strategies): none passes. Limit plans lose in every cell; stopping them is Rassam's call. Note: [[2026-12-07 Crypto strategies round 10]].
- [x] Crypto Delisting Notice Short in the paper forward test (D-173, 2026-12-07, Rassam: "add the delisting short to the forward test bot"). `data/binance_notices.py` + DSL `delisting_notice()` and `notice_atr()` + the strategy file; no scan, bot or broker change. Not a passed gate: round 10 holdout +0.53R on 182 trades, t 1.83 against 2.5, and "delistings only" was chosen after the look. Same entry bar and stop as the research on 149 of 149 trades.
- [x] Forward bot: no check while the lid is shut, scans timed on awake time (D-172, 2026-12-06, Rassam: "what happened
  here", "fix this too", "skip checks when the lid is closed", "check all"). Lid shut overnight: dark wakes started
  scans that froze, were called stopped and piled up, then filled Binance's limit at wake. `scan.py` awake-time
  `beat` and one rerun after a sleep, `watch.py` wall rule removed, `bot.py` reads `AppleClamshellState`. Open: one
  real lid-shut night on the new code.
- [x] v9 and Calm v4 retired, six follow-ups closed (D-171, 2026-12-06, Rassam: "retire worse strategies", "do all of
  this"): "buy stop" on the Screener row, the Paper tooltip and message; `stop_fills` in the forward brief; coin filter
  fixed (15 Binance perps were missing, `JUP`, `SYRUP` and 13 one-letter coins); `make batch end=`; `make lint` passes
  (finished research rounds left out, 33 failures fixed); holiday check done on NASDAQ only.
- [x] Evidence store follow-up (D-169 follow-up, 2026-12-06, Rassam: "do everything"): [[Elliott Wave]] has a dated
  section with what was measured and four rows in `config/evidence.yaml` (IDX wave 3 mixed, IDX ABC fails, crypto
  and US wave 3 fail); the "Also measured in this market" table uses the full panel width (`More` takes `wide`); closed-tab
  sweep run, 9 closed tabs read, one unsaved item (the Inbox card on the UI polish follow-up).
- [x] LSE Data and Quant → Models (D-170, 2026-12-06, Rassam: "check for safety risks and install and implement the
  live data", "PCA, gamma scalping, GARCH … do everything"): `lse-data` 3.0.3 checked and installed (optional source,
  key set 2026-12-06), `/api/live/ws` relay with an Origin check, five `lse.*` and four `quant.*` bot tools, and seven
  Models pages: GARCH, PCA, Correlation, Kalman filter, Gamma scalping, Order flow, Cross-venue. Five research notes,
  no edge in any. All seven pages read in the browser, 0 console errors. With the key: stream, options, series and
  calendar verified; four fixes (intraday reads that reach today skip LSE, since a day is stored only after it ends;
  flow takes start/end; calendar reads from today; tool texts); `*1!` futures stay on Yahoo. Full suite 1802 passed.
- [x] Quant concepts round 9 (D-168, 2026-12-05, Rassam's 19 slides + 5 report charts + "use the US CPI and PPI"):
  Quant → Risk tab (VaR/ES with breaches, drawdown, beta, HV vs EWMA vs GARCH, √n cone), Quant → Arbitrage tab (pairs
  and rolling cointegration, credit vs equity leads and lags, convertible payoff, family table), sentiment gauges and
  the vol-shock line on top of Macro; four tail rows in every backtest report; `quant.risk_profile` for the bots.
  No strategy change: 0 of 15 IDX concept cells and 0 of 2 crypto stat-arb books pass; gauges, CPI and PPI give no
  1-3 month direction. IDX tender offers: 29 trades, median +1.6%, not a strategy. Note: [[2026-12-05 Quant concepts round 9]].
- [x] Round 9 follow-up (D-168, 2026-12-06, "continue everything"): CPI lag 52 days at the source (`macro.LAG_DAYS`);
  the S2 mirror (residual momentum, `s3_mirror.py`) fails its design gate (Sharpe 0.87, holdout unread); the open TRUK
  and IPAC tenders checked, neither is a trade.
- [x] Evidence store (D-169, 2026-12-05, Rassam: "encode evidence for the rest of the concept notes", "fix all"):
  `config/evidence.yaml`, 92 quoted results from 62 concept notes by market; two notes that disagree read as mixed;
  "Also measured in this market" on the stock and coin Concepts tabs; bots' prompts read it. Fixes: `spec_note` on
  Listing Decay Short, the research pack's "n/a" lines for a price under every support, analysis builds one at a time.
  `make check` now flags `idx-intraday-abcd-reversal-v3` and `idx-turtle-breakout-sweep` (flags only).
- [x] Concept spine (D-166, 2026-12-05, Rassam: "link all of these together … deep in depth full analysis of a
  stock/coin … dont forget about the average down bot"): concept library, strategies and grades joined
  (`research/concepts.py`, `python -m lemma concepts`, part of `make check`); Coin analysis page; Concepts and
  Average down tabs on stock and coin analysis; 27 strategy notes linked to their concept notes. Link and flag, no
  rule changed.
- [x] Insider screen, live crypto on-chain feeds (D-167, 2026-12-05, Rassam: "make these for crypto insider, get
  more data aswell"): big Bitcoin, ETH and stablecoin moves, exchange flows, Hyperliquid smart money, Binance crowd,
  stablecoin supply and the neural core, from free sources only; GraphSense labels pinned + drop-ins + learned labels as
  the workaround; security review in [[On-chain Data Sources]]. No edge tested.
- [x] IDX forward bot and IDX paper wallet (D-163, 2026-12-05, Rassam: "a seperate paper wallet for only ihsg idx stocks
  on chart. same thing as the crypto forward test one"): the bot code takes a market, IDX keeps its own state folder,
  trades in the paper ledger's IDX account, no R:R minimum, checks weekdays 09:00-17:00 Jakarta, picks with
  `forward-picker-idx.md` (Haiku). Chart's Paper panel shows the IDX wallet and bot when an IDX stock is open; the
  Screener IDX tab has the bot. Paused until Rassam presses Play. Not tested: a real Haiku pick or IDX bot order,
  holidays, the protect rule on IDX.
- [x] Buy stops live on IDX daily strategies (D-165, 2026-12-05, Rassam: "wire it", "check everything"): the scan plans
  the order (`plan.entry_stop`), the Paper button and the IDX bot place a paper stop order that lives the strategy's
  sessions, counted from the bars. v10 and Alt v4 are `forward-testing`; v8 and Alt v3 `retired` as superseded. Replay
  of the last 36 sessions: 8 of 8 signals match the backtest rule; paper fills cost 0.044R a trade more (one tick).
  Open, Rassam's call: retire v9 and Calm v4 too, or let them run beside v10 and Calm v5.
- [x] Strategies round 8 (D-164, 2026-12-05): one change held on 2015-2017, a buy stop one tick above the signal bar's
  high, live 2 sessions (new engine entry `entry.stop`): v10 A 86.4, Alt v4 A 87.0, Calm v5 C 77.9. Failed: sector gate,
  Bybit and perp-only listings, unlock cliffs, ranking, strategy sets, failed-breakout exit, volume gates. Note:
  [[2026-12-05 Strategies round 8, new sources and structure]]
- [x] IDX round 7, trade anatomy (D-161, D-162, 2026-12-05): only 52-Week v9 (2 ATR stop) adopted, at the edge; no
  high-win-rate version; the confirmed-trades rule failed its holdout look. Note:
  [[2026-12-05 IDX strategies round 7, trade anatomy]]
- [x] Backtest of the bot's level-limit plans, 2020-2026 (D-157, 2026-12-05): 707,093 intraday and 73,814 swing plans,
  all 348 live plans rebuilt exactly. Intraday loses every year on both sides and both exits (-0.045R and -0.057R a
  plan). Swing follows the market's direction, with no level edge. Open, Rassam's call: keep or stop
  (`forward_bot.limit_offer`, 0 = off). Note: [[2026-12-05 Bot level-limit plans, 2020-2026 backtest]]
- [x] UI-wide polish and motion (D-156, 2026-12-05): every open, close, choice and fold animates from one kit (`styles/base.css`,
  `components/ui.tsx` Collapse + usePresence, `lib/motion.ts` sliding tab ink), durations by how often a thing is seen;
  gaps, orphans, cut text and stray dialog borders fixed on every screen; Esc/Delete no longer reach the chart behind a
  dialog. Open: Indicator/Volume Profile/Delta Flow dialogs close instantly, Desk doc reader untested.
- [x] Pump and dump round 1 (D-155, 2026-12-05): 7 pre-declared ideas on new free data (Binance top-trader and all-account ratios and open interest, Binance delisting/listing and Upbit listing announcements, IDX lock days read from the bars), about 15,000 versions by 1 Opus and 2 Sonnet agents: no finalist, no holdout look, no strategy file. Delisting short unjudged (too few events before 2024-07), Rassam's call. Note: [[2026-12-05 Pump and dump strategies, round 1]]
- [x] Brain Atlas update (D-153, 2026-12-05): backtest reports on retired strategy versions (`[[X v2]]`, `[[X (round 6
  F1)]]`) now link to their strategy family; loose notes 54 → 1, links 3,816 → 3,880.
- [x] Crypto round 7, new sources (D-152, 2026-12-05): perp premium, listing age and relative value searched before
  2024-07, edge critic, one holdout look each. Basis Fade and the BTC-laggard rebound failed (grade F); Listing Decay
  Short passed (+0.156R at 2x, demo +27.9%); Rassam: forward test it, now live in the bot at `backtesting` (app grade
  A via `--oos-from 2024-07-01`, scan `min_bars`). New DSL `basis(n)` and `listing_age()`.
  Rassam's stop-hunt levels (past EQL/EQH, 0.618/0.75) measured on the forward trades and every finalist: no help.
- [x] Forward bot cancels its own limit order when the plan drops out of the scan (D-151, 2026-12-04): reason
  `dropped`, counted as unfilled at 0R in the brief; Rassam's orders untouched; listed on each check in the bot panel.
- [x] Crypto round 6 brute force (D-150, 2026-12-04): about 351,000 versions (trend, rebound, ICT), designed before
  2024-07, one holdout look; nothing passed, two rebound finalists graded D and F. Rassam chose "retire F, pause v2":
  ICT v2-v5, Donchian v7 and Crash Rebound v2 retired; no live crypto strategy, the scan is watch-only and the bot
  trades limit plans only. Holdout script `scripts/research/crypto_round6/holdout.py` (one look per file hash).
- [x] World screen: Markets layer from 24 stock indexes, 62 countries with a cached World Bank answer, a Flat/Globe
  switch; Quant → Countries folded into it; hover cards on the market dots; resizable notifications (D-149, 2026-12-03).
  Found by the second obvault sweep of closed tabs.
- [x] World map, more countries (2026-12-05): 173 economies (every one the 1:110m outline draws, Kosovo as XKX) and
  38 stock indexes (+14 European and Turkish ones Yahoo carries); euro list now 20 shapes (Bulgaria since 2026-01-01);
  Fiji and Russia tag centres fixed (they sat across the date line). Still missing: about 40 small states with no shape
  (Malta, Bahrain, Mauritius…), and indexes Yahoo has no history for (Poland, Saudi Arabia, Chile, Thailand and others).
- [x] Stock analysis: the Research Analyst's answer as graphics (component gauges, bull/bear, valuation ranges,
  catalyst timeline) with the written answer folded under them; bots told to fill the new block keys (D-148).
- [x] Stock analysis stops waiting at 90 s with Try again, every `useQuery` Refresh/Try again shows loading on click
  (49 screens), `make stacks` dumps every thread of a stuck API to `data/cache/api-stacks.log` (D-146). The BBRI
  stall's cause was not caught. Found by the obvault sweep of closed tabs.
- [x] Average-Down Desk (D-139): `python -m lemma avgdown` (break-even, loss at the cancel level, staged adds in
  lots, limit checks, the move), bot `average-down` with five subagents, workflow `average-down`, note
  [[Averaging Down]]. Measured: no add rule has an edge on IDX; the desk caps the damage. Round 2 (D-141): per-stage
  cancel levels, flow readings, plan journal and `avgdown-review`, survivorship measured. Left: a paid run of the bot
  (classifier refused it from Claude), his sprite.
- [x] UI rebuilt after Rassam's reference screens (D-134): hub with a world map and a live tile per screen, a World
  map screen, a top bar instead of the sidebar, every screen one centred column with a title strip, tiles and panels
  (`ui/DESIGN.md`). Left: Screener's element count, Brief's long Picks panel, parts of Stock analysis and the Tester.
- [x] The forward bot can place limit plans (smallest size, best 15 of each kind per candle), and its panel shows what
  each scan did and why setups were left out (D-133).
- [x] Crypto brief after every 1h close, with the next 4 hours' direction and 80% range and a live record. The range
  holds, and the direction edge is small and below costs (D-132).
- [x] Paper trades on the chart: buy and sell arrows and a long or short box, for open and closed trades (D-131).
- [x] Scan fixes: each setup is compared with Bitcoin on its own timeframe (it could use another timeframe or the ETH/BTC
  ratio), and IDX intraday setups get their pump flag (D-127).
- [x] Forward-testing bot in the Screener (Play/Pause, a Haiku agent picks, size by confluence and confidence, capped at 1%)
  and a daily or on-request crypto brief (Bitcoin and alts, bull or bear; no edge shown, so only recorded on trades) (D-124); one paper position or
  order a coin, never stacked (D-125); a new scan at every check (D-126).
- [x] Limit long and short plans on the crypto Screener: beside each setup with a usable level, and for every coin with one in reach (All coins).
  Limit buttons place paper orders that expire; the brief judges limit trades apart and counts unfilled orders (D-123).
- [x] Forward testing: Paper buttons in the Screener (per setup and per strategy), a 100,000 paper balance (IDX stays at
  Rp 100 million) and a daily and weekly brief in the Tester with loss reviews and Improve for losing strategies (D-121).
- [x] Coins with Chinese names (哈基米USDT.P, 牛来USDT and others) open on the chart: the API's symbol check only allowed
  Latin letters. Saved backtests and news summaries keep the name, so two such coins never share a file. These charts
  update on the normal refresh: their Binance streams sent nothing in an 8-second test (2026-11-29).
- [x] Paper orders skip the margin-in-use limit (D-108 amendment, 2026-11-29).
- [x] Round 3: SL+ and early take-profit, perp fees, `taker()`, exit plans in the Screener, 11 exit plans tested on crypto
  (8 on daily), IDX and US. Crash Rebound v2 live; two new crypto intraday strategies failed the holdout (D-119).
- [x] Long/short box saved by time: the same place and length on every timeframe, closed hours skipped (D-120).
- [x] Screener popup on any screen with ⌘ J, a button on the chart, and a saved market and Intraday/Swing choice (D-118);
  paper orders no longer need the 2R minimum (D-108).
- [x] Crypto Screener: Binance and Bybit in one list with each exchange's logo, and crypto intraday screens all 559
  coins, watch only while no intraday strategy is live (D-117).
- [x] Several candle ranges per chart for Delta Flow and Volume Profile (select, move, resize, delete, undo), and
  copied TradingView drawings can be edited: pressing one makes it his own (D-130).
- [x] Delta Flow and Volume Profile / Fixed Range: TradingView's three settings tabs with Rassam's settings, and Delta Flow
  drawn where TradingView draws it (D-116).
- [x] Shift locks drawing and moving to horizontal, on every drawing tool and the long/short position; undo and redo
  cover the position; drawings no longer vanish on a timeframe change (D-115). The Shift-drag of the position's body is
  built but not verified (see Doing).
- [x] Paper trades: leverage per order on crypto, forex and commodities, no portfolio risk limits (per-trade checks
  stay), and refusals that name the limit and its units (D-108 and its amendment). The panel lists closed trades.
- [x] The Screener's scan window can show yesterday's results (`days_ago` on `/api/screener/today`).
- [x] Crypto Scan setups follow Rassam's R:R rule (under 1R not listed, under 2R capped at D, near-miss swings need 3R);
  trailing exits are judged by their backtest hit rates (D-109, D-110). The chart's structure map has a settings dialog
  with one checkbox per layer and a new Elliott layer (D-109; the dialog was not clicked through in a browser).
- [x] [[EMA 200 Rejection]] wired to the technicals subagent as context, which fixes the failing knowledge test (D-114).
- [x] IDX Brief picks come from the Screener's scan (intraday and swing), each with a chart and a computed analysis;
  setups without a full entry are labelled and never counted as trades (D-113).
- [x] One shared Binance futures request budget, with smaller candle and fill-check requests (D-112).
- [x] Crypto scans read every listed coin: Bybit requests are paced and any coin that cannot be read is named (D-111).
- [x] Live Binance prices over Binance's public websockets (D-099): the chart's last candle moves with the kline stream,
  and watchlist rows and symbol details tick with a combined miniTicker stream (spot and perps), at most once a second.
  Other venues keep the REST poll. Finance plugins (D-100): equity-research, earnings-reviewer and market-researcher
  installed at user scope after a SkillSpector `--no-llm` scan; nothing from himself65/finance-skills.
- [x] Addy Osmani's agent-skills plugin installed at user scope after a SkillSpector `--no-llm` scan: 38 HIGH
  findings read, all false positives; about 4,234 always-on tokens per session (D-098).
- [x] Tester "Crypto coins" tab over every Binance (496) and Bybit (494) coin perpetual, perps backtestable now that
  funding is charged, Screener scans every coin (no $5M floor), coins-only lists on both venues (D-097). Same day (D-096):
  long/short box redone like TradingView, labels kept on their boxes, Shift+scroll log fix, Remove drawings takes the
  TradingView copies, paper broker SL/TP fields, all TA on Screener chart buttons.
- [x] Screener chart button draws the setup, and Lemma's own paper broker (D-096): structure map + SMC layers and
  the scan's plan box on open; market/limit/stop orders with SL/TP on 1m bars, risk.yaml checks, chart Paper panel,
  rays for open positions; then all TA layers on open, SL/TP fields per position, Shift+scroll log-scale fix (seen in
  a browser). Next ideas: equity curve, feed the hunt's takes into the broker once a strategy is graded B+.
- [x] Chart history to the listing (D-095): IDX/US intraday pages no longer stop a year early (yfinance date read in
  Jakarta time crossed its 730-day limit; `_start_for` clamps a day inside, test in `tests/test_api_routes.py`). ALII 4h
  page 2 went from 0 to 422 bars back to 2024-11-29. Every dropdown is the app's own `Select` (7 native `<select>`s in
  the Alert, SMC, Delta Flow, Drawing and Indicator dialogs and the Brief date): no macOS popup left.
- [x] Chart = TradingView workspace (D-090): every drawing tool with settings and favourites, his 6,133 TradingView drawings and 45 templates, indicator legend bar and settings, top bar with alerts/replay/layouts, price-axis "+", live price countdown, symbol details panel, ⌘Z/⌘⇧Z, magnet ⌘, resizable panels
- [x] Chart like TradingView (D-089): 11 intervals, RSI and MACD panes, Volume Profile / Fixed Range, LuxAlgo SMC (139 of 141 labels match), candle range for the profiles, drawing bar and settings dialogs with Rassam's 45 TradingView templates, redrawn toolbar icons
- [x] Stock analysis chart draws market structure (D-088): swings, BOS/CHoCH, trend lines, S/R zones, Fibonacci, gaps, averages, volume, each with a switch (`src/lemma/research/structure_map.py`, `GET /api/structure-map`); report charts load 1000 bars; written answer in two columns and other half-empty panels filled
- [x] Splash rebuilt as a live ASCII film (D-087): typed `Lemma_`, turning glass prism, spectrum; scene in `ui/src/splash/prism.ts`, drawn by `splash.worker.ts` on a worker canvas (sharp at any size, keeps playing while the app starts), 2.8 s; ChatGPT's baked WebP sheets removed, its study kept in `ui/assets/splash/render_prism.py`
- [x] UI rework: one motion scale and one tab bar; Tester result panel visible again; text moved behind `Info` / `More` on Home, News, Screener, Plan, Tester, Brief and Quant with every figure kept; bot task form with symbol, timeframe and quick asks; IHSG Monte Carlo dialog centred and aligned; 3D drag follows the pointer; quieter loading placeholders (D-083, D-085)
- [x] App name is Lemma and it opens with an ASCII prism splash (D-086): `config/settings.yaml` `app.name`, `ui/src/splash/` (timeline `prism.ts`, browser animations in `Splash.tsx`, test `ui/tests/splash.test.ts`), mounted in `App.tsx`; the Mac app keeps its storage folder (`desktop/main.js`). Measured: on screen 933 ms in Chromium and 909-917 ms in the Mac window, keeps playing while app start-up blocks script, plays once per window load. Repo, package, vault and bot prompts keep the name Lemma
- [x] Time-series tests and quant anomalies (D-084): `quant/diagnostics.py` (ADF, Ljung-Box on volatility-scaled returns, Jarque-Bera, variance ratio, Johansen), Quant tab Tests, Stock analysis "How the price behaves", IHSG behaviour line in the brief, Monte Carlo independence check + Streaks model, DSL `vratio` `autocorr`; 22 new concept notes, 33 grown, all 9 bots wired; [[2026-11-27 Time-series tests on IDX]], [[2026-11-27 Quant anomalies on IDX]]; 52-Week v7/v8 and Calm Uptrend v3 replace v6/v4/v2 (demo +144.6%, +156.3%, +54.6%). Checked: pytest 893 passed, make check 0 errors, tsc clean, UI tests 30 pass, Tests tab and Stock analysis seen in a browser.
- [x] Trend lines by rule and full chart history (D-091): `ta/chartlines.py` (tangent support/resistance with touch counts, broken lines, channels, double tops/bottoms, RSI divergence), brief stock pages and IHSG carry every bar (3M to All), layer switches, Stock analysis to 5,000 bars. Checked: 913 tests, ALII/BUMI/IHSG on screen. Not checked: intraday, all 25 pages
- [x] No-picks review (D-092): `breadth()` reads bars without a timezone, the Brief's and the Screener's bars carry their symbol, the Brief's pick note and a "This session" column say what stopped each strategy; fundamentals tested as a filter and rejected (`scripts/research/idx_fundamental_flags.py`). Checked: 917 tests, Screener scan 52 errors to 0, table read on screen. Not checked: a live day with breadth above 40%
- [x] Crypto lab + pump study + Screener Scan popup (D-094): crypto batches (`binance_top`, both sides, funding), Donchian v2 / Pullback / Donchian at A and Squeeze at C (one long-trend bet), no intraday edge, pump study null; `screener/scan.py` + `tradegrade.py` + `ScanDialog.tsx`; 13 dead crypto strategies rejected. Checked: 964 tests, popup and Pumps view in a browser. Not checked: US intraday and Bybit scans, a forward test
- [x] New IDX strategy [[IDX Foreign Accumulation]] (grade C, 5 of 6 gates, pooled out-of-sample +0.28R over 851 trades, demo +5.9%); DSL gets `foreign_net(n)` and `foreign_buy_days(n)`; three weak-market ideas and the foreign-flow filter on trend entries tested and rejected; new panels checked in a browser; TPIA/BRPT/CUAN flags confirmed in filings, INDY flag removed and the rule tightened (D-080)
- [x] Exchange listing board and special notations load from www.idx.id (`data/notations.py`, cached a day): 58 stocks on the monitoring board, 14 with a PKPU petition; Stock analysis shows the warning first and the Screener marks such candidates. Of the 88 liquid stocks only SMGR carries a mark (F, a minor OJK sanction) (D-080)
- [x] Earnings-quality sweep of the 88 liquid IDX stocks ([[2026-11-26 IDX earnings-quality sweep]]): 5 P/E traps (TPIA, BRPT, CUAN, INDY, AYAM); the stocks that move the index far beyond their weight are the ones with no or thin core profit (`scripts/research/idx_quality_sweep.py`, D-077)
- [x] Batch backtests stop when Yahoo blocks the machine (`SourceDown`) and the error names yfinance's real reason instead of "intraday history is limited"; other strategies' latest runs checked, no real failures (D-078)
- [x] IDX strategies refit and re-concept ([[2026-11-26 Why known setups fail on IDX]], D-075, D-076): the entry pattern is not the edge on IDX, market breadth is. New DSL function `breadth(n)` ([[Market Breadth]], `make breadth`). 12 strategies rebuilt on one chassis (breadth filter, 3+ strength checks, 3 ATR stop, no target, trend or hold exit): grades 3 C / 1 D / 11 F → 6 C / 2 D / 7 F, every replaced file with a higher demo-account return; old files in the Tester archive. Brief pick floor C → D. Monte Carlo: scenario model (Beta win rate, Poisson trade count, Triangular cost), strong-trades filter (3+ confluences), Re-run button. Round 3 (D-079, three research agents): three shared hourly entry filters, a 4 ATR trailing exit and two exit fixes take the grades to 11 C / 4 D / 0 F with no demo-account return lowered. B and A were not reached: on IDX half the stocks trade once, so the share of winning stocks equals the win rate, and only a short-hold dip reversal clears 50%.
- [x] Measured the research desks' plan form on IDX ([[2026-11-26 Stop on close and scale-in on IDX]], 1,926 trades): a closing stop is worse than a touch stop on buy-zone entries and no different on breakouts; buying in steps does not beat one entry. No `stop_on: close` and no scale-in in the engine (D-077)
- [x] Six paid reports read, audited and scored ([[Analyst Report Playbook]], scorecard: 0 of 8 calls reached the first target in their own horizon); Stock analysis gets an earnings-quality test, stress checks, a readiness checklist and an action table by price band (`research.quality`); Quant gets a Sectors tab (`quant.sectors`: top 5 stocks = 36% of the index's daily variance); eight new concept notes wired into the bots (D-077)
- [x] IDX brief: IHSG call (walk-forward model, honest hit rate: 59.0% at 08:45 against 52.3%, no edge at 16:30), Monte Carlo pop-up, Today in the IHSG (summary, why, levels, scenarios), folding panels, Stock analysis "Link to the IHSG"; six new IDX intraday strategies tested on LQ45 and rejected, swing v4 attempts rejected; hourly clean-filter bug fixed ([[2026-11-26 IHSG direction model]], D-072)
- [x] Quant: Stochastic tab (Heston 3D density fitted to live options, GARCH, Merton jumps, mean reversion, each with its out-of-sample check), Macro tab (FRED liquidity, credit, real yield, dollar, curve), options-desk volatility surface with Sigma axis and Vol table / Term / Skew / Forwards views ([[Stochastic Models]], D-070)
- [x] Study: stochastic indicators, CAPM and factors, options flow, macro and fundamentals learned and tested; nothing beat its baseline out of sample, so ten signals go "on trial" in the screener loop and [[Market Theories]] keeps the ledger (D-067)
- [x] Strategy Tester's right column explains the picked strategy: steps, concept cards with a detector-checked sketch and a real example chart (`config/concepts.yaml`, D-059)
- [x] Seasonality: market groups (US indexes, Asia-Pacific, Europe, Americas, Middle East & Africa, Commodities, Forex, Crypto), 23 world stock indexes checked on Yahoo (Nikkei, Shanghai, Hang Seng, KOSPI, TAIEX, Sensex, Nifty, ASX 200, STI, KLCI, NZX 50, FTSE, DAX, CAC, Euro Stoxx 50, AEX, SMI, IBEX, TSX, Bovespa, IPC, TA-125, JSE Top 40) and a two-market compare (move-together r, both typical years, month table); Overview returns table kept at 13 assets (D-068)
- [x] Stock batches run in their own process and save progress every 2 s, so an API reload no longer kills them; a dead worker shows where it stopped (D-066)
- [x] Hold rules per trade kind (swing ≤6 months with a soft exit from 5, intraday ≤15 trading days with a soft exit from 5, Bagger mode uncapped), grade caps on breadth, top-3 trades and small wins, and a Rp 100 jt demo account on every stock batch under `config/risk.yaml` (D-064, D-065)
- [x] Stock analysis keeps the Research Analyst answer per stock; closing queue, CLV pressure and market-wide brokers as free stand-ins; IHSG (IDX:COMPOSITE) tops the watchlist (D-063)
- [x] Strategies can be deleted from the Tester (hover icons), kept in an archive and restored (D-062)
- [x] Breaking news pop-up: verified stories only (official, trusted outlet or 2+ outlets), hoax and denial veto, links open the source (D-058)
- [x] Tester → Build: start from a built strategy (dropdown grouped by market), Replace it with the next unused -vN (old file archived, only if the new one passes at least as many gates) or branch a New strategy, and tick which saved runs the Strategy Lab learns from; `python -m lemma strategy-archive` (D-073)
- [x] Market knowledge wired to the bots: `knowledge:` by use (method, context, sizing, evidence, source), tools' `notes:`, 90 notes read, a "Knowledge · Brain → Bots" canvas, Knowledge map in the Agent Map, Atlas links, and a hook that asks for every new note to be wired (D-069)
- [x] IDX Brief rework (D-061): measured daily view (no direction edge at 16:30; S&P night calls the close only through the gap), picks only from strategies graded C or better with TP1-TP3, most active brokers, Tester "Not graded" group, stock batches graded, and a Stock analysis tab (verdict first; session, performance, foreign flow, setups, company, ownership, financials, corporate actions) checked against IPOT for BUMI
- [x] IDX setups can be graded now: stock batches on LQ45 / All IDX count as graded results (D-061; replaces the D-033 card)
- [x] Range forecast: next session's high-low range (HAR + vol index, out of sample) for NQ, NDX, ES, SPX, RTY, gold, oil, BTC, IHSG; size table under `config/risk.yaml` in Quant → Volatility; `python -m lemma range`; Trade Planner's sizer and level-mapper read it ([[Range Forecast]], D-071)
- [x] VIX, GEX and Itô's lemma learned from the sources, then measured (D-057): Quant → Volatility tab (VIX regime, handle table, variance premium, term structure, dealer gamma for NDX/QQQ/SPX, NDX/QQQ open interest from Nasdaq.com when Yahoo blanks it), a US-volatility block in the IDX Brief (IHSG next session by VIX handle, sessions before the brief only); notes [[Itô's Lemma]], [[VIX]], [[VIX Decomposition]], [[Gamma Exposure (GEX)]]. Two of four cheat-sheet claims failed (VVIX above 150, VVIX-up-while-VIX-flat); GEX levels untestable on free data (historical open interest is paid)
- [x] Liquidation map for BTC/ETH/SOL perpetuals (D-060): modelled from Bybit 5-minute open interest × assumed leverage, Chart side panel and tool `data.liquidations` for the level-mapper; tested on 180 days: the stop-hunt reversal and the bigger-cluster magnet showed no edge, a close through a long cluster preceded 4-hour rises on all three coins (idea logged, not a strategy); note [[Liquidation Heatmap]]
- [x] Top bar "Coming up" (replaces the removed Search bar): next market-moving events rolling up one at a time with a countdown; a red LIVE badge while an event with an official stream is in its window, click opens the Fed or White House page (`components/UpNext.tsx`, `events.py`, `config/events.yaml`, `/api/events`; 617 tests pass; tested with mocked events in a scratch build; `ui/dist` not rebuilt, the weekly calendar feed was failing when checked) (D-055, 2026-11-25)
- [x] News: 3-month symbol search on Google + Bing + IDX announcements, other-company filter, code digest, Haiku summary (6 h cache), News Desk popup on a click (D-053)
- [x] Research Analyst and Portfolio Manager prompts: personas and long-horizon / portfolio principles (D-053)
- [x] Strategy Tester by market (D-045 to D-049, 2026-11-25): NASDAQ stocks tab and All IDX (~840) beside LQ45; strategy list grouped by market; 18 market-specific strategies (IDX, NASDAQ, crypto; Elliott wave 3, harmonic PRZ, AB=CD via new DSL `harmonic_zone` / `abcd`); per-trade net % against Rassam's minimums (swing 10%, intraday 3%); stock runs read like a single backtest (6 pooled gates, Overview / Performance / Trades / Monte Carlo / Analysis with MAE-MFE / Stocks); history per strategy; per-strategy targets he can edit (`config/targets.yaml`); junk filter (Rp 5 floor, liquidity, suspension, pumps) plus a Haiku pump reviewer (built, not run); engine fixes: OOS equity no longer counts a trade entered in-sample, MFE/MAE on every trade, batch report written before "done". Best find: [[IDX 52-Week High Hold]] v2 steady +0.2R across years before tick costs, about +0.05R after
- [x] Strategy Lab runs no longer cut off (D-052): a plain-text stream event crashed the backend and killed the run; odd lines are skipped and a server error now reaches the UI; answers render in the tester like the Desk report (2026-11-25)
- [x] Security and credit protocol: `SECURITY.md`, `make security`, SkillSpector audit of 173 skills; fixed DNS rebinding on the API and nested paid bot runs (D-041)
- [x] IDX closing best bid/offer kept from the exchange's daily summary (`brief/data.py`) (D-051)
- [x] Desk: "Stop run" on the stage caption and "Stop <bot>" under the task box, so a run can be ended with the report window closed (the live view already had one); tested against a mocked stream, no credits, not on a real run; `ui/dist` not rebuilt (2026-11-25)
- [x] Desk tab: a panel under the stage lists all 9 bots (Screener included) with model, steps, `when` conditions and subagents, and the 5 workflows as step lists; a "All bots and workflows" button on the stage scrolls to it, a bot's name opens its task box (`desk/Flows.tsx`, `/api/bots` gains `model` and `steps`, new `/api/workflows`; 601 tests pass, measured in a scratch build; `ui/dist` not rebuilt) (2026-11-25)
- [x] Claude usage ring and VS Code bar: Anthropic's usage endpoint answered 429 to every caller (polled about once a minute by both); both now call it at most once per 10 minutes and the ring names the 429 instead of "open Claude Code" (`core/usage.py` `FETCH_S`, `tests/test_usage.py`, 570 tests pass). Numbers return only once the limit lifts; not yet seen live (2026-11-25)
- [x] Strategy Tester rework (D-044): strategies list + summaries, Tune (free) / Improve with AI / Build tabs, IDX multi-stock (swing, intraday), stop-order engine mode; gold range breakout tested: reject
- [x] Three CreepyStocks modules learned (D-042): 20 candlestick patterns, trend lines and nine harmonic patterns as causal detectors and DSL names (`candle()`, `body_pct()`, `shadow_ratio()`, `range_norm()`, `trendline()`); eight concept notes, each measured on IDX daily and BTC; none is a signal ([[Candlestick Patterns]], [[Trend Line]], [[Pivot Points]], [[Harmonic Patterns]], [[Chart Patterns]])
- [x] IDX brief data fault fixed (D-043): bars were flat where the exchange published no opening price; loader keeps the real high and low and takes the open from Yahoo; backtest rerun, verdict unchanged
- [x] IDX end-of-day brief (D-038): Brief screen after Screener, `python -m lemma brief`, written by the API after each close; IHSG range bands (82% hit out of sample), US-night table, foreign flow from the exchange's summaries, risk map, stock pages with computed drawings (levels, Fibonacci, XABCD, position boxes on Lemma charts only). Its intraday and swing picks FAIL the day-by-day backtest ([[2026-11-24 IDX Brief day-by-day]]) and show as a paper watchlist
- [x] Quant section replaces the Heatmap tab (D-037): return distribution, 3D implied-volatility surface and yield curve, COT positioning, rates and volatility, returns heatmap, seasonality, release calendar, 23 economies; treemap kept as "Market map" (`/api/quant/*`, `src/lemma/quant/`, `ui/src/quant/`; Yahoo, CFTC, US Treasury, World Bank, Forex Factory)
- [x] Plan screen Evidence panel: its strategy picker is the same `Select` now (2026-11-25; `tsc` clean, UI tests 17 pass, not looked at in the running app)
- [x] Strategy Tester dropdowns (Strategy, Timeframe): one custom `Select` in the app's look, keyboard and mouse, replaces the browser's `<select>` (D-036)
- [x] Range-based volatility (Yang-Zhang, GK-YZ, Garman-Klass, Rogers-Satchell, Parkinson): ta library, DSL, Screener YZ VOL column, hunt volatility regime, measured note [[Volatility Estimators]] (D-035)
- [x] Chart and Plan crash fixed: state saved before forex/commodities had no equity for them (`store.ts` merges defaults); UI rebuilt
- [x] Brain Atlas: the app's knowledge (vault notes, decisions, bots, tools, strategies, DSL, feeds) as a rotatable 3D map in six regions, opened from the bottom-left (D-040)
- [x] Quant volatility surface never empty: BTC and ETH from Deribit's free API, quoted around the clock, default BTC; Nasdaq 100 kept for US hours (D-039)
- [x] Knowledge: [[HVN and LVN]] (measured on BTC 1h: no fast lane through LVNs) and [[CFD]] (rules, costs, measured gold futures–spot gap)
- [x] Forex and commodities: 14 FX pairs + DXY, 18 futures (gold, silver, oil…) on free Yahoo data; search aliases, heatmap tabs, FX/CME session lights, a news panel, research step, costs and risk placeholders (D-034)
- [x] Strategy grades A–F from real-data backtests ([[Strategy Grades]]) and the Screener rebuilt as a paper hunter: scan → graded setups → plan → risk → Opus final call, learning loop ([[Screener Lessons]], D-033)
- [x] Stuck bot runs fixed and the live view rebuilt: runs isolated from Claude tabs, refuse instead of waiting, a stall watchdog and Stop, a data pack fetched before the run, phases, team cards and a timeline (D-031)
- [x] Research pack: CreepyStocks-style research page for the Research Analyst, built by code from free data (price, MAs, RVOL, breakout, targets, position cost, flow stand-in, 8/10 verdict; AYAM cost 391.63 vs 391.72) (`src/lemma/research/pack.py`, `python -m lemma pack`, `/api/research/pack`, [[Position Cost Distribution]], D-032)
- [x] News: importance labels (13 keyword categories in `config/news.yaml`), an Important filter and a search box for one stock or coin (`/api/news/search`, D-030)
- [x] Desk backdrop redrawn from Rassam's alpine photo as ASCII art (`ui/assets/desk/gen_mountains.py` → `ui/src/desk/mountainArt.ts`; code rain became snow, D-029)
- [x] First "release": 355 paths committed and pushed to `origin/main` as `42088be` (`make check` 0 errors, `make test` 309 passed; repo is private)
- [x] TradingView: stacked Fib on BYBIT:XRPUSDT.P cleaned (older Fib removed, layout saved); other symbols not cleaned, see Next

- [x] Concept library: 20 concept notes + [[Quant]] map (orderflow, AMT/TPO/VWAP, Elliott, Fibonacci, AMD, inducement, Orochi, quant maths) with figures measured on free Binance data (`scripts/concept_figures.py`, D-028)
- [x] Screener section (Orion Terminal table): crypto perps on Binance/Bybit with OI, funding, trades, VLT; IDX/US daily screens; quick filters; Screener bot panel (`/api/screener`, D-025)
- [x] Scaffold: agents (9 bots / 39 subagents / 5 workflows, since 8 / 38 / 5 (D-024)), vault, configs
- [x] Agent Map (Mermaid) + n8n-style Agent Canvas
- [x] Strategy DSL (85 functions, causality-tested) + native engine + backtesting.py adapter
- [x] IS/OOS/2×-cost report with gates → vault
- [x] Claude-subscription runtime (`make agent`) + Claude Code skills + dev mode
- [x] Lectern working rules + trigger words ported ([[Trigger Words]], D-013); VS Code usage bar installed
- [x] TradingView drawings pulled (450 across 13 symbols) to `config/tradingview/drawings-2026-11-24.json` via browser chart + CDP; Desktop app rejects the debug flag
- [x] Home watchlist: "+" to add, collapsible groups, remove and change a symbol, real crypto and IDX lists, small chart per row (D-023)
- [x] Recolour: blue-black with red highlights (D-022)
- [x] TradingView drawings in Lemma, every drawing tool built, draggable favorites bar (D-026)
- [x] Orchestrator bot removed (D-024)
- [x] Desk live view: animated activity + steps while a bot runs (D-027)
- [x] Terminal UI rebuilt on TradingView's layout: Home, Chart, Heatmap (US/IDX/crypto), Strategy Tester, Trade Plan, Desk + workflow map, Claude usage ring (D-011)
- [x] Home rebuilt on Stockbit's layout with free data only: watchlist · chart + tabs · quote panel with key-level ladder, recent sessions, IDX ARA/ARB (`/api/snapshot`, D-018)
- [x] ICT/SMC concepts coded: 22 zone detectors in `ta/zones.py` (OB, supply/demand, S/R, SR flip, CISD, golden zone, 0.75 fib, POI/AOI, breakout retest) + 12 concept notes; DSL now 107 functions
- [x] Strategy research loop: `make improve` (IS-only grid with plateau pick, OOS, 2× costs, walk-forward, Monte Carlo) + Strategy Lab bot on Sonnet (`model=`); 4 ICT/SMC strategies + 4 v2, none passes its gates or kill rule (D-017)
- [x] Strategy Tester Monte Carlo tab: 2,000 reshuffles of a saved result's trades as equity fan, drawdown-from-peak paths with the risk.yaml limits and the share of runs that hit each, trade recap, return and drawdown histograms, return-vs-drawdown cloud (`/api/backtests/{id}/monte-carlo`, same method and seed as the gate, D-020)
- [x] Home quote panel fits at ≤1240 px: recent-sessions table and stats grid no longer clip (content-sized columns, measured at 1100 and 1240)
- [x] Desk scene: monochrome animated ASCII backdrop with code glyphs, muted pixel-art bots (D-014)
- [x] TradingView setup exported once to `config/tradingview/` (settings, favourites, watchlists, indicators); no runtime dependency on TradingView (D-014)
- [x] `premarket_gappers.sh` (stocks + crypto) and VS Code auto-start tasks + F5 launch config
- [x] FastAPI routes for the UI (`docs/api.md`): candles, quotes, backtests, plan sizing, bots, agent map, heatmap, Claude usage (D-015)
- [x] Mac desktop app (`desktop/`, Electron): starts its own backend on port 47615, `make desktop-app` (D-010, D-015)
- [x] Look reworked to the previous Two-Block Print design: darker warm ground with a pastel-red tint, seals, hairline panels; movers ticker mounted (D-012)
- [x] Chart loads older history as you scroll left: 500-bar pages via `/api/candles?end=`, joined onto the live window without gaps (D-021)
- [x] Left drawing toolbar copied from Rassam's TradingView screenshot: same slots and groups, hover flyouts (horizontal line, short), stay in drawing mode, lock drawings, zoom in (D-021)
- [x] Desk report window: verdict, stat tiles, candle chart with levels, bar comparisons, score, checks, typeset answer; bots add a `lemma` JSON block on Desk runs (`agents/_desk/report.md`, D-016)
- [x] IDX round 5: stock-clustered grade cap (52-Week v8 and Alt v3 at A), `exit.manage` partials / break-even / ATR trail, picks with trade grade, risk, Days per TP, IHSG chart from 1995, two new swing strategies at C; every new hourly version failed out of sample (D-093)

## Parked

- [ ] Live execution (off by design, D-005)


%% kanban:settings
```
{"kanban-plugin":"basic"}
```
%%
