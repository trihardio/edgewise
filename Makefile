# Python that builds .venv: system python3 if >=3.11, else a uv-managed one.
# shortcut: <3.14 cap is untested above 3.13 (wheel availability), lift after one install on 3.14.
BASEPY ?= $(shell python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null && echo python3 || uv python find --system '>=3.11,<3.14' 2>/dev/null || echo python3)
PY := $(shell [ -x .venv/bin/python ] && echo .venv/bin/python || echo python3)
EW := PYTHONPATH=src $(PY) -m edgewise

.PHONY: help security improve brief brief-backtest basepy setup api ui-setup ui ui-build desktop-setup desktop desktop-app run-all doctor dev map canvas check test lint sync-claude \
        strategy validate backtest backtest-plot demo agent

help:            ## list commands
	@grep -E '^[a-z-]+:.*## ' Makefile | sed 's/:.*## /\t/' | expand -t 18

# ── setup ─────────────────────────────────────────────────────────────────────
setup:           ## create .venv and install everything
	$(BASEPY) -m venv .venv
	.venv/bin/pip install -U pip
	.venv/bin/pip install -e ".[all,dev]"

basepy:
	@echo $(BASEPY)

api:             ## start the API at http://127.0.0.1:8000 (docs at /docs), reloads on edit
	PYTHONPATH=src $(PY) -m uvicorn edgewise.api.app:app --host 127.0.0.1 --port 8000 --reload --reload-dir src

ui-setup:        ## install the web UI's packages (once): npm install in ui/
	npm --prefix ui install

ui:              ## run the web UI with live reload at http://127.0.0.1:5173 (needs `make api` running)
	npm --prefix ui run dev

ui-build:        ## build the web UI into ui/dist (the API and the Mac app serve it)
	npm --prefix ui run build

desktop-setup:   ## install the Mac app's tooling (once): npm install in desktop/
	npm --prefix desktop install

desktop:         ## run the Mac app unpackaged (own window, starts the backend itself)
	npm --prefix desktop start

desktop-app:     ## build the .app into desktop/out/ (drag it to /Applications)
	npm --prefix desktop run package
	@echo "Drag the .app above to /Applications to keep it in the Dock."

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

concepts:        ## real-market examples for the Strategy panel's concept cards (config/concept-examples.json); c=<id> for one
	$(PY) scripts/concept_examples.py $(c)

check:           ## validate only (non-zero exit on errors)
	$(PY) scripts/agent_map.py --check

sync-claude:     ## export bots' subagents to .claude/agents/edgewise (use them in Claude Code)
	$(EW) sync-claude

test:            ## run tests
	$(PY) -m pytest -q

lint:            ## ruff
	$(PY) -m ruff check src scripts tests

security:        ## static security pass (SECURITY.md): SkillSpector --no-llm on project skills, secrets, guards. No tokens.
	@command -v skillspector >/dev/null || { echo "install: uv tool install --python 3.13 git+https://github.com/NVIDIA/skillspector.git"; exit 1; }
	skillspector scan .claude/skills --recursive --max-skills 100 --no-llm --format terminal || true
	@! git grep -n -I -E "(sk-ant-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY)" -- . ':!tests/*' || { echo "SECRET-LIKE STRING TRACKED IN GIT (above)"; exit 1; }
	@git check-ignore -q .env && git check-ignore -q data/screener/journal.jsonl || { echo ".env or data/screener is not git-ignored"; exit 1; }
	$(PY) -m pytest -q tests/test_security.py

# ── strategies ────────────────────────────────────────────────────────────────
strategy:        ## new strategy:  make strategy name="London Sweep FVG"
	$(EW) new-strategy "$(name)"

validate:        ## check a strategy:  make validate s=strategies/x.yaml [symbol=…] [tf=…]
	$(EW) validate $(s) $(if $(symbol),--symbol $(symbol)) $(if $(tf),--tf $(tf))

backtest:        ## backtest:  make backtest s=strategies/x.yaml [symbol=IDX:BBRI] [tf=1d] [start=…] [end=…]
	$(EW) backtest $(s) $(if $(symbol),--symbol $(symbol)) $(if $(tf),--tf $(tf)) $(if $(start),--start $(start)) $(if $(end),--end $(end))

batch:           ## one strategy over many IDX or NASDAQ stocks:  make batch s=strategies/x.yaml [universe=idx_all|lq45|ndx100] [filter=clean|none] [mode=swing|intraday] [symbols="IDX:BBRI IDX:TLKM"] [start=…]
	$(EW) batch $(s) $(if $(universe),--universe $(universe)) $(if $(filter),--filter $(filter)) $(if $(mode),--mode $(mode)) $(if $(symbols),--symbols $(symbols)) $(if $(start),--start $(start))

breadth:         ## no AI: rebuild the IDX market-breadth table the DSL function breadth(n) reads (about 2 minutes)
	$(EW) breadth

pumps:           ## no AI: list likely IDX pump-and-dumps (input for the pump reviewer):  make pumps [days=120] [top=30]
	$(EW) pumps $(if $(days),--days $(days)) $(if $(top),--top $(top))

pump-review:     ## paid (Haiku): review the flagged stocks; clean stock batches then skip the ones it calls manipulated
	$(EW) agent pump-review "Review the pump candidates and write data/cache/pump_review.json"

improve:         ## tune a strategy's params: (in-sample) + out-of-sample, walk-forward, Monte Carlo:  make improve s=strategies/x.yaml [symbol=…] [tf=…]
	$(EW) improve $(s) $(if $(symbol),--symbol $(symbol)) $(if $(tf),--tf $(tf)) $(if $(start),--start $(start)) $(if $(end),--end $(end))

backtest-plot:   ## same strategy through backtesting.py → interactive HTML chart in data/results/
	$(EW) backtest $(s) --engine backtestingpy $(if $(symbol),--symbol $(symbol)) $(if $(tf),--tf $(tf))

demo:            ## offline demo on synthetic data
	$(EW) demo

# ── agents (Claude subscription) ──────────────────────────────────────────────
brief:           ## IDX end-of-day brief: fetch the newest bars and write today's brief (free data, no AI)
	$(EW) brief --update

brief-backtest:  ## replay the IDX brief day by day and score it (writes the scorecard and the vault report)
	$(EW) brief-backtest

agent:           ## run a bot:  make agent bot=strategy-lab task="…"  [dry=1] [model=sonnet|haiku|opus]
	$(EW) agent $(bot) "$(task)" $(if $(dry),--dry-run) $(if $(model),--model $(model))
