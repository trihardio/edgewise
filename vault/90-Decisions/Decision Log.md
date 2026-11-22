---
type: decision
tags: [decisions]
updated: 2026-11-23
---
# Decision Log

Format: **ID · title**: status (proposed / accepted / superseded) · date · decision · why · consequences.
Claude doesn't change an accepted decision without a new entry.

## D-001 · Python core
**accepted** · 2026-11-23
Python 3.11+ for data, detectors, backtesting and agents. `backtesting.py` is Python, and so are the data
libraries (yfinance, ccxt, pandas).

## D-002 · Config-driven agent framework
**accepted** · 2026-11-23
Bots, subagents, workflows and tools are YAML + markdown files, not code. One loader (`edgewise.core.registry`)
validates them; `make map` regenerates the Agent Map and Agent Canvas. Runtime: Claude Agent SDK (Phase 4).
*Why:* you can see, tweak and version every agent without touching Python, and Claude can edit them safely.

## D-003 · TradingView integration
**proposed** · 2026-11-23
TradingView has no general public API for pulling data or placing trades. So: (1) **Lightweight Charts**
(open-source TradingView charts) in the UI, (2) **TradingView alerts → webhook** into the local API (feeds the
forward tester; webhooks need a paid TradingView plan, so verify yours), (3) **Pine Script export** of strategies for visual checks.

## D-004 · UI stack
**proposed** · 2026-11-23
**React + TypeScript (Vite)**, with **React Flow** for the Agent Studio (an editable version of the n8n-style
Agent Canvas) and **TradingView Lightweight Charts** for charts. Talks to a FastAPI backend.
*Why:* matches the n8n-style node editor you want, and lives with your other React apps.

## D-007 · Visual design is Rassam's; avoid template terminal looks
**accepted** · 2026-11-23
No UI screens or styling until Rassam asks. He'll design it in VS Code with impeccable and other design skills.
It must not resemble the generic exchange-terminal and crypto-dashboard examples in `ui/references/avoid/`.
The Agent Studio follows the node-graph references in `ui/references/agent-studio/`.

## D-005 · Live execution off
**accepted** · 2026-11-23
Paper/forward testing only. Exchange/broker keys read-only. Enabling live trading requires a new decision
here plus `execution.live_enabled: true`.

## D-006 · One detector library for ICT and SMC
**accepted** · 2026-11-23
Shared concepts (FVG, OB, structure, liquidity) get one implementation in `src/edgewise/ta`. ICT/SMC naming
differences are documented in concept notes, not duplicated in code.

## D-008 · Agents run on Rassam's Claude subscription (personal use only)
**accepted** · 2026-11-23
Bots run through the local Claude Code CLI in headless mode (`claude -p`, see `src/edgewise/core/claude_cli.py`),
which uses the claude.ai Pro/Max login when no `ANTHROPIC_API_KEY` is set. Edgewise strips that key for agent
runs (`agents.backend: claude-subscription`). Subagents are passed with `--agents`; bots are also exported to
`.claude/agents/edgewise/` for interactive use in VS Code.
*Constraints:* personal use on Rassam's own machine only. Anthropic does not allow third-party products to offer
claude.ai login to others; if Edgewise were ever shared, switch `backend` to `anthropic-api`. Agent runs count
toward the plan's usage limits. Never use `--bare` (it ignores the subscription login).

## D-009 · Strategies as YAML rules + native engine, backtesting.py for charts
**accepted** · 2026-11-23
Strategies are written as YAML (`strategies/*.yaml`) in a sandboxed expression DSL (`docs/strategy-dsl.md`,
85 functions, each tested for lookahead). The native engine (`src/edgewise/backtest/engine.py`) is the source of
truth: next-bar-open fills, stop-before-target, gap fills, risk sizing, IDX lots, asymmetric fees, R-multiples,
IS/OOS/2×-cost report with gates. backtesting.py (`--engine backtestingpy`) is used for interactive charts and
optimisation. Python Strategy classes in `src/edgewise/strategies/<family>/` remain possible for logic the DSL can't express.
