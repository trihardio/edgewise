PY := $(shell [ -x .venv/bin/python ] && echo .venv/bin/python || echo python3)
EW := PYTHONPATH=src $(PY) -m edgewise

.PHONY: help setup run-all doctor dev map canvas check test lint sync-claude \
        strategy validate backtest backtest-plot demo agent

help:            ## list commands
	@grep -E '^[a-z-]+:.*## ' Makefile | sed 's/:.*## /\t/' | expand -t 18

# ── setup ─────────────────────────────────────────────────────────────────────
setup:           ## create .venv and install everything
	python3 -m venv .venv
	.venv/bin/pip install -U pip
	.venv/bin/pip install -e ".[all,dev]"

run-all:         ## run every pending setup step in RUN_ALL.md (idempotent)
	bash scripts/run_all.sh

doctor:          ## check python deps, Claude Code CLI, subscription auth
	$(EW) doctor

# ── dev mode ──────────────────────────────────────────────────────────────────
dev:             ## watch agents/, workflows/, config/, strategies/ → auto-validate + redraw map/canvas
	PYTHONPATH=src $(PY) scripts/dev.py

map:             ## validate framework + regenerate Agent Map (vault) and Agent Canvas (docs/)
	$(PY) scripts/agent_map.py
	$(PY) scripts/agent_canvas.py

canvas:          ## regenerate + open the n8n-style Agent Canvas
	$(PY) scripts/agent_canvas.py
	open docs/agent-canvas.html

check:           ## validate only (non-zero exit on errors)
	$(PY) scripts/agent_map.py --check

sync-claude:     ## export bots' subagents to .claude/agents/edgewise (use them in Claude Code)
	$(EW) sync-claude

test:            ## run tests
	$(PY) -m pytest -q

lint:            ## ruff
	$(PY) -m ruff check src scripts tests

# ── strategies ────────────────────────────────────────────────────────────────
strategy:        ## new strategy:  make strategy name="London Sweep FVG"
	$(EW) new-strategy "$(name)"

validate:        ## check a strategy:  make validate s=strategies/x.yaml [symbol=…] [tf=…]
	$(EW) validate $(s) $(if $(symbol),--symbol $(symbol)) $(if $(tf),--tf $(tf))

backtest:        ## backtest:  make backtest s=strategies/x.yaml [symbol=IDX:BBRI] [tf=1d] [start=…] [end=…]
	$(EW) backtest $(s) $(if $(symbol),--symbol $(symbol)) $(if $(tf),--tf $(tf)) $(if $(start),--start $(start)) $(if $(end),--end $(end))

backtest-plot:   ## same strategy through backtesting.py → interactive HTML chart in data/results/
	$(EW) backtest $(s) --engine backtestingpy $(if $(symbol),--symbol $(symbol)) $(if $(tf),--tf $(tf))

demo:            ## offline demo on synthetic data
	$(EW) demo

# ── agents (Claude subscription) ──────────────────────────────────────────────
agent:           ## run a bot:  make agent bot=strategy-lab task="…"  [dry=1]
	$(EW) agent $(bot) "$(task)" $(if $(dry),--dry-run)
