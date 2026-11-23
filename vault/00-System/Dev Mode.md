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
- macOS file names ignore case, so `report.ts` and `Report.tsx` in one folder resolve to the same module. Vite then
  serves the wrong file and the app goes blank ("does not provide an export named …"). Give such files different
  names (the Desk parser is `answer.ts` for this reason) and restart `make ui` if Vite keeps the stale path.
