# Python that builds .venv: system python3 if >=3.11, else a uv-managed one.
# shortcut: <3.14 cap is untested above 3.13 (wheel availability), lift after one install on 3.14.
BASEPY ?= $(shell python3 -c 'import sys; sys.exit(sys.version_info < (3, 11))' 2>/dev/null && echo python3 || uv python find --system '>=3.11,<3.14' 2>/dev/null || echo python3)
PY := $(shell [ -x .venv/bin/python ] && echo .venv/bin/python || echo python3)
EW := PYTHONPATH=src $(PY) -m lemma

.PHONY: help memory security improve brief crypto-brief onchain-labels brief-backtest basepy setup api api-reload api-service api-service-off stacksui-setup ui ui-build desktop-setup desktop desktop-app run-all doctor dev map canvas check app-check test lint sync-claude \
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

# Reloads only on `make api-reload`, not on every save: a reload waits for running requests, so a tab's save during a scan
# froze the whole API (16.9 s behind a 20 s request in a test, 2026-12-04). It waits 5 s at most, then drops them.
api:             ## start the API at http://127.0.0.1:8000 (docs at /docs); picks up code changes on `make api-reload`
	@# One owner for :8000: when the launchd agent (make api-service) already runs it, the VS Code task stops here.
	@# One shell for check and start: an `exit` on its own recipe line would only end that line's shell.
	@if curl -fsS -m 2 http://127.0.0.1:8000/health >/dev/null 2>&1; then \
		echo "The API already answers on :8000 (make api-service keeps it up); make api-reload loads new code."; \
	else \
		mkdir -p data/cache/reload && \
		PYTHONPATH=src $(PY) -m uvicorn lemma.api.app:app --host 127.0.0.1 --port 8000 --timeout-graceful-shutdown 5 --reload --reload-dir data/cache/reload \
			--reload-exclude '*.py' --reload-include api.reload; \
	fi

api-reload:      ## restart `make api` so it runs the current code (do it once a backend change is finished)
	@# A reload ends this backend's bot runs and Improve jobs, so it waits for them (up to 30 minutes, the longest a run may take).
	@for i in $$(seq 360); do \
		n=$$(curl -fsS -m 5 http://127.0.0.1:8000/api/bots/live 2>/dev/null | grep -o '"key"' | wc -l | tr -d ' '); \
		[ "$${n:-0}" = 0 ] && break; [ $$i = 1 ] && echo "Waiting for $$n bot run(s) or Improve job(s) to finish first."; sleep 5; done
	@mkdir -p data/cache/reload && date > data/cache/reload/api.reload && echo "make api reloads now (if it runs with this Makefile's flags)"

api-service:     ## keep `make api` up from login on, also with VS Code closed (launchd; log ~/Library/Logs/lemma-api.log)
	@scripts/api_service.sh install

api-service-off: ## remove the launchd API agent and stop its API
	@scripts/api_service.sh uninstall

# With --reload the reloader and its worker both hold the port; SIGUSR1 to the reloader would stop the API (no handler
# there), so this picks the child. The Mac app runs `make api` too (D-181), so :8000 covers it; a single process is used as it is.
stacks:          ## API stuck? append every thread's stack to data/cache/api-stacks.log (port=… for another server)
	@port=$(or $(port),8000); pids="$$(lsof -tiTCP:$$port -sTCP:LISTEN | tr '\n' ' ')"; \
	[ -n "$$pids" ] || { echo "Nothing listens on port $$port."; exit 1; }; \
	w=; for p in $$pids; do case " $$pids " in *" $$(ps -o ppid= -p $$p | tr -d ' ') "*) w=$$p;; esac; done; \
	w=$${w:-$$pids}; [ $$(echo $$w | wc -w) -eq 1 ] || { echo "Several servers on port $$port ($$w): send SIGUSR1 by hand."; exit 1; }; \
	case "$$(ps -o command= -p $$w)" in *--reload*) echo "Only the reloader ($$w) listens: its worker is shutting down or stuck." \
		"SIGUSR1 would stop the API (2026-12-05), so nothing was sent; the worker is a child of $$w (pgrep -P $$w)."; exit 1;; esac; \
	kill -USR1 $$w && echo "Stacks of PID $$w appended to data/cache/api-stacks.log"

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

desktop-constraints: ## pin the download's library versions to this .venv (desktop/constraints.txt; commit it)
	$(PY) -m pip freeze --exclude-editable > desktop/constraints.txt

desktop-dist:    ## the download for this Mac (zip in desktop/out/; Windows is built on GitHub, D-203): code + uv, set up on first launch
	$(MAKE) desktop-constraints ui-build
	cd desktop && node package.js --dist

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
	$(EW) concepts --check

app-check:       ## the running app: do the pages answer in time, no paper account stopped, every screen opens (reads only)
	$(PY) scripts/app_check.py

memory:          ## no AI: refresh the search index and the start page a new Claude chat reads (part of "saveall")
	$(EW) recall --start

sync-claude:     ## export bots' subagents to .claude/agents/lemma (use them in Claude Code)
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

batch:           ## one strategy over many IDX or NASDAQ stocks:  make batch s=strategies/x.yaml [universe=idx_all|lq45|ndx100] [filter=clean|none] [mode=swing|intraday] [symbols="IDX:BBRI IDX:TLKM"] [start=…] [end=YYYY-MM-DD, exclusive]
	$(EW) batch $(s) $(if $(universe),--universe $(universe)) $(if $(filter),--filter $(filter)) $(if $(mode),--mode $(mode)) $(if $(symbols),--symbols $(symbols)) $(if $(start),--start $(start)) $(if $(end),--end $(end))

breadth:         ## no AI: rebuild the IDX market-breadth table the DSL function breadth(n) reads (about 2 minutes)
	$(EW) breadth

pumps:           ## no AI: list likely IDX pump-and-dumps (input for the pump reviewer):  make pumps [days=120] [top=30]
	$(EW) pumps $(if $(days),--days $(days)) $(if $(top),--top $(top))

pump-review:     ## paid (Sonnet): review the flagged stocks; clean stock batches then skip the ones it calls manipulated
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

onchain-labels:  ## fetch the free label packs behind the Insider screen's exchange flows (GraphSense, pinned in config/onchain.yaml)
	$(EW) onchain labels

crypto-brief:    ## the next 4 hours, and is Bitcoin bull or bear, and are alts? Up to the last 1h close (free data, no AI)
	$(EW) crypto-brief

brief-backtest:  ## replay the IDX brief day by day and score it (writes the scorecard and the vault report)
	$(EW) brief-backtest

agent:           ## run a bot:  make agent bot=strategy-lab task="…"  [dry=1] [model=sonnet|haiku|opus]
	$(EW) agent $(bot) "$(task)" $(if $(dry),--dry-run) $(if $(model),--model $(model))
