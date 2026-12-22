---
type: system
tags: [system, roadmap]
updated: 2026-11-23
---
# Roadmap

Build in this order. Each phase ends with something usable.

> **State on 2026-12-22:** the ticks below stop at 2026-11-23 and undercount what exists. Built since, outside this list's
> order: IDX and crypto paper forward tests (D-121, D-163), daily briefs, the news, insider, world, quant and screener screens in
> `ui/src/views/`, the Mac and Windows app (D-203) and Pip, the assistant (D-202). [[Start Here]] and [[Dev Board]] hold the current state.

## Phase 0: Setup ✅
- [x] Repo skeleton, configs, risk limits (placeholders), tool registry
- [x] Agent framework: 9 bots, 39 subagents, 5 workflows (now 8 / 38 / 5, D-024) as editable YAML + markdown
- [x] Agent Map (Mermaid) + n8n-style Agent Canvas, generated from the YAML
- [x] Obsidian vault structure, templates, strategy MOCs
- [ ] **Rassam:** set real numbers in `config/risk.yaml`, broker fees in `config/markets.yaml`, watchlists

## Phase 0.5: Strategy base ✅
- [x] Strategy YAML + sandboxed DSL (85 indicator/structure/session functions, causality-tested)
- [x] Native engine (next-open fills, stop-first, gaps, risk sizing, IDX lots, fees/slippage)
- [x] IS / OOS / 2× costs report with gates → `40-Backtests/`; backtesting.py adapter for HTML charts
- [x] CLI + make targets + Claude skills (`/new-strategy`, `/backtest`)
- [x] Claude-subscription agent runtime (`make agent`), dev mode (`make dev`), `run all`

## Phase 1: Data layer
- [x] `data.ohlcv`: yfinance (US + IDX `.JK`), ccxt (CEX), CSV, synthetic. Verify on your Mac via `run all`
- [ ] DEX OHLCV (GeckoTerminal/DexScreener), `data.quote`
- [ ] Parquet cache + data-quality checks
- [ ] Data-quality checks (gaps, splits, timezones)
- [ ] Decide paid vs free sources (see [[Data Sources]])

## Phase 2: Backtest engine
- [x] `backtesting.py` adapter (charts/optimise) + native engine with fees, slippage, IDX lots
- [x] In-sample/out-of-sample split, 2× cost stress · [ ] walk-forward, Monte Carlo, IDX tick/ARA-ARB modelling
- [x] Report writer → `40-Backtests/`
- [ ] First baseline strategy (simple trend-following) to validate the pipeline end to end

## Phase 3: Detector library (`src/edgewise/ta`)
- [ ] Confirmed swings, BOS/CHoCH/MSS, dealing range, premium/discount
- [ ] FVG/IFVG, order blocks, breakers, liquidity pools, sweeps
- [ ] Sessions/kill zones/opens; volume profile; crypto orderflow (delta, CVD)
- [ ] Unit tests on synthetic data for every detector

## Phase 4: Agent runtime + Agent Studio
- [ ] Runtime: run bots/workflows from YAML with the Claude Agent SDK; log every run
- [ ] Research + backtest bots first, then strategy-lab
- [ ] **Agent Studio** in the React UI: the Agent Canvas becomes editable (drag nodes, edit prompt/model/tools, save back to YAML) with live run highlighting

## Phase 5: News, insider/on-chain, screener
- [ ] News collectors + calendar; SEC Form 4/13F; IDX disclosures; on-chain providers
- [ ] Screener presets; memecoin safety checks

## Phase 6: Trade planner, portfolio, forward test
- [ ] Positions CSV → metrics, risk checks, journal
- [ ] Trade plans with confluence + sizing
- [ ] Paper forward-testing; daily brief + weekly review on a schedule

## Phase 7: Terminal UI + TradingView
- [ ] Panels: chart (TradingView Lightweight Charts) with zones/levels/signals, watchlist, research, news, on-chain, planner, portfolio, backtests
- [ ] TradingView alerts → webhook → forward tester; Pine export for visual checks
