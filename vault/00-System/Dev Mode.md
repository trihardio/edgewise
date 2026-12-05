---
type: system
tags: [system, dev]
updated: 2026-11-23
---
# Dev Mode: ideas ⇄ Claude ⇄ the app

Three places, one loop. Everything is files, so every step can pick up where the last one left off.

```
 ① IDEAS (Obsidian)        ② CLAUDE (VS Code)             ③ THE APP (terminal / browser)
 05-Inbox/Ideas.md   ──►   /new-strategy  /next  /idea ──► make dev · make backtest · make canvas
 Dev Board · notes   ◄──   writes YAML, code, vault notes ◄── reports land in vault/40-Backtests
        ▲                                                              │
        └──────────────── review results, tick TODO.md ◄───────────────┘
```

## Keywords you can type in Claude Code
| Say | What happens |
|---|---|
| `run all` | Runs every pending setup step (`RUN_ALL.md`), fixes what it can, tells you what needs you |
| `/idea <anything>` | Files it in `05-Inbox/Ideas.md`, tagged strategy / feature / research / question |
| `/new-strategy <rules in words>` | Turns your description into `strategies/<name>.yaml` + a vault spec, validates it |
| `/backtest <file> [symbol] [tf]` | Runs it, explains the verdict, proposes the next iteration |
| `/next` | Reads TODO, Dev Board and Roadmap and proposes the next build step; moves cards as work happens |
| `obvault` | Updates the vault and shared memory, then relays `obvault` to the other Claude tabs ([[Trigger Words]]) |
| `release` | Commits the whole tree and pushes `main` after `make check` and `make test` pass ([[Trigger Words]]) |
| `im going to sleep` | Takes the recommended option at every question and logs it in the Decision Log ([[Trigger Words]]) |

## Commands in the terminal
| Command | Use |
|---|---|
| `make dev` | Leave running while you edit: agents/workflows → Agent Map + Canvas redraw; strategies → auto-validate |
| `make strategy name="…"` · `make validate s=…` · `make backtest s=…` | Strategy loop without Claude |
| `make canvas` | Open the n8n-style map of every bot |
| `make agent bot=research task="…"` | Run a bot headless on your Claude subscription (`dry=1` to preview) |
| `make help` | Everything else |

## Where things live
| Thing | Place | Who edits |
|---|---|---|
| Raw ideas | `05-Inbox/Ideas.md` | you (Claude files `/idea` here) |
| Build work | [[Dev Board]] | Claude, with you |
| Your personal to-dos | `TODO.md` (repo root) | you |
| Pending setup steps | `RUN_ALL.md` | Claude adds, `run all` executes |
| Strategy rules | `strategies/*.yaml` | both |
| Strategy reasoning | `10-Strategies/Strategies/*.md` | both |
| Results | `40-Backtests/` | the app |
| Bot behaviour | `agents/` (`make canvas` to see it) | both |
| Decisions | [[Decision Log]] | Claude proposes, you accept |

## Rules of the loop
1. Ideas never get lost: anything half-formed goes to the Inbox first.
2. A strategy is always **YAML + note**: rules in YAML, the *why* in the note.
3. Every backtest leaves a report, especially the failures.
4. When something can't run where Claude is, it goes into `RUN_ALL.md` and you say **run all**.

## Quirks
- Saved app state outlives the code: `terminal.v1` in localStorage kept `equity` for idx/us/crypto only, so after forex and
  commodities were added the Chart and Plan tabs crashed on `equity.commodity.replace` (2026-11-24). `store.ts load()` now
  merges `equity` with the defaults; any new per-market field needs the same deep merge.
- A server started from a Claude Code tab's shell (`make api` run by Claude) carries that tab's `CLAUDE_CODE_*` session
  variables. Bot runs used to inherit them and send their permission prompts to that tab, where they waited forever
  (D-031). `claude_cli` now strips them, but anything else that spawns `claude` must do the same.
- macOS file names ignore case, so `report.ts` and `Report.tsx` in one folder resolve to the same module. Vite then
  serves the wrong file and the app goes blank ("does not provide an export named …"). Give such files different
  names (the Desk parser is `answer.ts` for this reason) and restart `make ui` if Vite keeps the stale path.
- Home and the Chart view both use the class `.wl-row` for their watchlist rows. A Home rule written without scope squeezed
  the ticker names out of the Chart watchlist (2026-11-24). Scope Home's rules to `.home-open.wl-row`, and check both views
  after touching either.
- Several Claude tabs share one working tree and one `uvicorn --reload` on port 8000. A tab that wires `App.tsx` before it
  creates the view file makes Vite show "Failed to resolve import" for everyone (the `ScreenerView` overlay, 2026-11-24): wait
  for the files, then run `npx tsc -b` before blaming your own change. The API hung twice that day: once for good (`kill -9`
  the stuck process and restart it), once while another tab's heavy Screener load ran.
- `uvicorn --reload --reload-dir src` restarts the API whenever any tab saves a `.py` file under `src/`. Work that runs
  inside the API process (threads, in-memory jobs) dies with it, without a trace. Long jobs belong in their own process
  that writes its progress to disk (stock batches do this since D-066; a 23:13 All IDX run died at 44/838 when another
  tab saved `quant/optionsflow.py`).
  **Since D-144 (2026-12-04):** `make api` reloads only on `make api-reload`, not on a save. Run it once your backend
  change is finished, so Rassam's app runs it. A reload waits for every running request (a bot run, a scan), and the
  API answers nothing meanwhile, so reload once, not after each edit.
