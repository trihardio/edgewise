# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

delegated: React + TypeScript (Vite), TradingView Lightweight Charts, FastAPI backend (Decision Log D-004), wrapped as a Mac desktop app with Electron. Rassam asked for a Mac desktop app on 2026-11-23 and left the stack to Claude.

## Users

One person: Rassam, trading his own money. He researches, backtests and plans trades in IDX (Indonesia) stocks, US stocks and crypto (majors, alts, memecoins), on his Mac, in sessions that follow each market's hours.

## Product Purpose

A personal trading terminal for research, backtesting, forward-testing and portfolio management. Success means a trade idea goes from "looks good" to a written plan with evidence: a strategy that passed its backtest gates, and a plan with entry, stop, targets, R:R and size inside his risk limits.

## Positioning

It never places a live order. Every number on screen comes from his own strategy files, his own risk limits and backtests that include fees, slippage and IDX lot sizes. An exchange terminal exists to make ordering fast; this one exists to make the decision before the order honest.

## Operating Context

- Strategies are YAML files in `strategies/`; each backtest writes a report to the Obsidian vault in `vault/40-Backtests/`.
- Hard risk limits live in `config/risk.yaml`; market rules (IDX lots of 100, fees, sessions) in `config/markets.yaml`.
- Data comes from yfinance (IDX, US) and Binance through ccxt (crypto).
- Symbols follow TradingView style: `IDX:BBRI`, `NASDAQ:AAPL`, `BINANCE:BTCUSDT`.
- Time is stored in UTC and shown in his display timezone.

## Capabilities and Constraints

- Built (2026-11-23): Home, chart + watchlist, market heatmap (US / IDX / crypto), backtests, trade planner, Desk (bots as low-polygon people in a log cabin, read-only workflow map, run a bot), Claude plan usage in the sidebar.
- Not built yet: portfolio, news, insider/on-chain, screener, editable Agent Studio.
- Live order execution is off. Paper and forward testing only. No screen may send an order to a broker.
- A strategy is not called profitable until it passes `config/risk.yaml → backtest_gates` and a forward test. In-sample and out-of-sample results are always reported separately.
- A backtest verdict is one of the engine's own words (for example ITERATE); the UI does not soften or rename it.
- Undecided: the product name. Rassam dislikes "Lemma" and rejected Ember, Kestrel and Tessera. The name is kept in one place until he picks one.

## Brand Commitments

- Look, set by Rassam on 2026-12-22 (Decision Log D-219, replaces D-216's graphite and periwinkle): a trading terminal in the manner of Bloomberg and hedge-fund desks, in his red (`#ff5c6c`) on oxblood black. Panes tile edge to edge, corners are square, a command line and function codes lead every screen. He does not want blue-purple. The chart pane keeps his TradingView chart colours. Tokens live in `ui/src/styles/tokens.css`.
- Still rejected: the rounded card dashboards and cute vector robots in `ui/references/avoid/`. Bots are people with a job, drawn as low-polygon models with small painted textures (Megabonk look, D-237).
- Voice: a senior analyst working for one client. Evidence first, risk first, no hype.

## Evidence on Hand

- Two example strategies: `strategies/examples/ema-pullback.yaml`, `strategies/examples/ict-sweep-fvg.yaml`.
- Two real backtest reports in `vault/40-Backtests/` (BTC 4h from Binance, and a synthetic demo). Both verdicts are ITERATE.
- No real portfolio, no real watchlist yet: `config/markets.yaml` watchlists are placeholders.

## Product Principles

1. Risk before reward: the stop, the size and the limit check are shown before any upside.
2. Evidence is labelled: in-sample, out-of-sample, synthetic and real data are never mixed without a label.
3. Nothing is sent: the terminal plans and tests; it does not execute.
4. One trader, one screen: no accounts, no onboarding, no marketing.
