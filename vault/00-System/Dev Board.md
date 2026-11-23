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
- [ ] Drawing toolbar slots shown but not built: Fibonacci, Patterns, Shapes, Text, Icons, and the `|✦|` slot (what it does in TradingView is unknown: ask Rassam) (D-021)


## Next

- [ ] Chart: Rassam's favourite intervals (1m…W, needs backend timeframes) + floating favourite-drawings toolbar + 12 missing tools (awaiting go)
- [ ] Import Rassam's 2 TradingView watchlists (Bybit perps, forex need loader support)
- [ ] One real Desk run (e.g. Trade Planner) to check bots fill the `edgewise` chart block (paid, awaiting go) (D-016)
- [ ] Strategies: Rassam's real Binance fee tier, spot vs perps, then model funding before more tests; retire SR Flip + Silver Bullet? (awaiting Rassam, D-017)
- [ ] IDX ARA/ARB bands expire 2026-12-31: set BEI's symmetric 2027 bands in `config/markets.yaml`
- [ ] Premarket gappers: catalyst source Benzinga → Google News RSS (awaiting Rassam)

- [ ] Phase 1: data layer hardening (cache to parquet, data-quality checks, IDX corporate actions)
- [ ] First real strategy from Rassam via /new-strategy


## Doing



## Done

- [x] Concept library: 20 concept notes + [[Quant]] map (orderflow, AMT/TPO/VWAP, Elliott, Fibonacci, AMD, inducement, Orochi, quant maths) with figures measured on free Binance data (`scripts/concept_figures.py`, D-028)
- [x] Screener section (Orion Terminal table): crypto perps on Binance/Bybit with OI, funding, trades, VLT; IDX/US daily screens; quick filters; Screener bot panel (`/api/screener`, D-025)
- [x] Scaffold: agents (9 bots / 39 subagents / 5 workflows, since 8 / 38 / 5 (D-024)), vault, configs
- [x] Agent Map (Mermaid) + n8n-style Agent Canvas
- [x] Strategy DSL (85 functions, causality-tested) + native engine + backtesting.py adapter
- [x] IS/OOS/2×-cost report with gates → vault
- [x] Claude-subscription runtime (`make agent`) + Claude Code skills + dev mode
- [x] Lectern working rules + trigger words ported ([[Trigger Words]], D-013); VS Code usage bar installed
- [x] TradingView drawings pulled (450 across 13 symbols) to `config/tradingview/drawings-2026-11-24.json` via browser chart + CDP; Desktop app rejects the debug flag
- [x] Home watchlist: "+" to add, real crypto and IDX lists, small chart per row (D-023)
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
