---
kanban-plugin: basic
type: system
tags: [system, dev]
---

## Inbox

- [ ] Breaker blocks detector (order blocks done: `in_ob_bull/bear` in `ta/zones.py`)
- [ ] Volume-profile VAH/VAL (POC exists)
- [ ] True delta/CVD from crypto trade data
- [ ] Hurst / half-life / cointegration for pairs
- [ ] Drawing style dialog: colour, width and text size cannot be changed after drawing; fib trend extension is not drawn (D-026)
- [ ] **Pump-and-dump profit mode (Rassam, 2026-11-25: "I will be doing that later")**: a third batch filter mode "pumps only" (entries only while `pumps.pump_expr` is true, or only stocks `pump_review.json` calls manipulated) and a strategy that rides or fades pumps, with IDX limit locks (ARA/ARB) modelled on exit. Build on `src/edgewise/backtest/pumps.py`; do not remove the rule or the review file (D-048)
- [ ] Home watchlists: IDX rows between INET and MDKA (and any after WIFI) were off screen in Rassam's Stockbit screenshots; the US list is still the placeholder (D-023)


## Next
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
- [ ] One real Desk run (e.g. Trade Planner) to check bots fill the `edgewise` chart block, and to watch the live activity view on a real stream (`/api/bots/{id}/stream` was only tested with a captured sample and a scripted stream) (paid, awaiting go) (D-016, D-027)
- [ ] Strategies: Rassam's real Binance fee tier, spot vs perps, then model funding before more tests; retire SR Flip + Silver Bullet? (awaiting Rassam, D-017)
- [ ] IDX ARA/ARB bands expire 2026-12-31: set BEI's symmetric 2027 bands in `config/markets.yaml`
- [ ] Premarket gappers: catalyst source Benzinga → Google News RSS (awaiting Rassam)

- [ ] Phase 1: data layer hardening (cache to parquet, data-quality checks, IDX corporate actions)
- [ ] First real strategy from Rassam via /new-strategy


- [ ] TradingView: SOL (2 Fibs) and TAO (3 Fibs) may overlap but the API gives no coordinates for them; LINK, ZEC, LTC, SUI, HYPE, ADA, DOGE not scanned (awaiting Rassam's go to delete the older Fibs)
## Doing



## Done
- [x] Chart = TradingView workspace (D-090): every drawing tool with settings and favourites, his 6,133 TradingView drawings and 45 templates, indicator legend bar and settings, top bar with alerts/replay/layouts, price-axis "+", live price countdown, symbol details panel, ⌘Z/⌘⇧Z, magnet ⌘, resizable panels
- [x] Chart like TradingView (D-089): 11 intervals, RSI and MACD panes, Volume Profile / Fixed Range, LuxAlgo SMC (139 of 141 labels match), candle range for the profiles, drawing bar and settings dialogs with Rassam's 45 TradingView templates, redrawn toolbar icons
- [x] Stock analysis chart draws market structure (D-088): swings, BOS/CHoCH, trend lines, S/R zones, Fibonacci, gaps, averages, volume, each with a switch (`src/edgewise/research/structure_map.py`, `GET /api/structure-map`); report charts load 1000 bars; written answer in two columns and other half-empty panels filled
- [x] Splash rebuilt as a live ASCII film (D-087): typed `Lemma_`, turning glass prism, spectrum; scene in `ui/src/splash/prism.ts`, drawn by `splash.worker.ts` on a worker canvas (sharp at any size, keeps playing while the app starts), 2.8 s; ChatGPT's baked WebP sheets removed, its study kept in `ui/assets/splash/render_prism.py`
- [x] UI rework: one motion scale and one tab bar; Tester result panel visible again; text moved behind `Info` / `More` on Home, News, Screener, Plan, Tester, Brief and Quant with every figure kept; bot task form with symbol, timeframe and quick asks; IHSG Monte Carlo dialog centred and aligned; 3D drag follows the pointer; quieter loading placeholders (D-083, D-085)
- [x] App name is Lemma and it opens with an ASCII prism splash (D-086): `config/settings.yaml` `app.name`, `ui/src/splash/` (timeline `prism.ts`, browser animations in `Splash.tsx`, test `ui/tests/splash.test.ts`), mounted in `App.tsx`; the Mac app keeps its storage folder (`desktop/main.js`). Measured: on screen 933 ms in Chromium and 909-917 ms in the Mac window, keeps playing while app start-up blocks script, plays once per window load. Repo, package, vault and bot prompts keep the name Edgewise
- [x] Time-series tests and quant anomalies (D-084): `quant/diagnostics.py` (ADF, Ljung-Box on volatility-scaled returns, Jarque-Bera, variance ratio, Johansen), Quant tab Tests, Stock analysis "How the price behaves", IHSG behaviour line in the brief, Monte Carlo independence check + Streaks model, DSL `vratio` `autocorr`; 22 new concept notes, 33 grown, all 9 bots wired; [[2026-11-27 Time-series tests on IDX]], [[2026-11-27 Quant anomalies on IDX]]; 52-Week v7/v8 and Calm Uptrend v3 replace v6/v4/v2 (demo +144.6%, +156.3%, +54.6%). Checked: pytest 893 passed, make check 0 errors, tsc clean, UI tests 30 pass, Tests tab and Stock analysis seen in a browser.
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
- [x] Tester → Build: start from a built strategy (dropdown grouped by market), Replace it with the next unused -vN (old file archived, only if the new one passes at least as many gates) or branch a New strategy, and tick which saved runs the Strategy Lab learns from; `python -m edgewise strategy-archive` (D-073)
- [x] Market knowledge wired to the bots: `knowledge:` by use (method, context, sizing, evidence, source), tools' `notes:`, 90 notes read, a "Knowledge · Brain → Bots" canvas, Knowledge map in the Agent Map, Atlas links, and a hook that asks for every new note to be wired (D-069)
- [x] IDX Brief rework (D-061): measured daily view (no direction edge at 16:30; S&P night calls the close only through the gap), picks only from strategies graded C or better with TP1-TP3, most active brokers, Tester "Not graded" group, stock batches graded, and a Stock analysis tab (verdict first; session, performance, foreign flow, setups, company, ownership, financials, corporate actions) checked against IPOT for BUMI
- [x] IDX setups can be graded now: stock batches on LQ45 / All IDX count as graded results (D-061; replaces the D-033 card)
- [x] Range forecast: next session's high-low range (HAR + vol index, out of sample) for NQ, NDX, ES, SPX, RTY, gold, oil, BTC, IHSG; size table under `config/risk.yaml` in Quant → Volatility; `python -m edgewise range`; Trade Planner's sizer and level-mapper read it ([[Range Forecast]], D-071)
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
- [x] IDX end-of-day brief (D-038): Brief screen after Screener, `python -m edgewise brief`, written by the API after each close; IHSG range bands (82% hit out of sample), US-night table, foreign flow from the exchange's summaries, risk map, stock pages with computed drawings (levels, Fibonacci, XABCD, position boxes on Edgewise charts only). Its intraday and swing picks FAIL the day-by-day backtest ([[2026-11-24 IDX Brief day-by-day]]) and show as a paper watchlist
- [x] Quant section replaces the Heatmap tab (D-037): return distribution, 3D implied-volatility surface and yield curve, COT positioning, rates and volatility, returns heatmap, seasonality, release calendar, 23 economies; treemap kept as "Market map" (`/api/quant/*`, `src/edgewise/quant/`, `ui/src/quant/`; Yahoo, CFTC, US Treasury, World Bank, Forex Factory)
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
- [x] Research pack: CreepyStocks-style research page for the Research Analyst, built by code from free data (price, MAs, RVOL, breakout, targets, position cost, flow stand-in, 8/10 verdict; AYAM cost 391.63 vs 391.72) (`src/edgewise/research/pack.py`, `python -m edgewise pack`, `/api/research/pack`, [[Position Cost Distribution]], D-032)
- [x] News: importance labels (13 keyword categories in `config/news.yaml`), an Important filter and a search box for one stock or coin (`/api/news/search`, D-030)
- [x] Desk backdrop redrawn from Rassam's alpine photo as ASCII art (`ui/assets/desk/gen_mountains.py` → `ui/src/desk/mountainArt.ts`; code rain became snow, D-029)
- [x] First "release": 355 paths committed and pushed to `origin/main` as `882e9df` (`make check` 0 errors, `make test` 309 passed; repo is private)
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
- [x] TradingView drawings in Edgewise, every drawing tool built, draggable favorites bar (D-026)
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
- [x] Desk report window: verdict, stat tiles, candle chart with levels, bar comparisons, score, checks, typeset answer; bots add an `edgewise` JSON block on Desk runs (`agents/_desk/report.md`, D-016)

## Parked

- [ ] Live execution (off by design, D-005)


%% kanban:settings
```
{"kanban-plugin":"basic"}
```
%%
