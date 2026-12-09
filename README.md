# Edgewise

A personal analyst desk for **IDX stocks, US stocks and crypto**: research, news, insider and on-chain
tracking, screening, strategy design (ICT / SMC / orderflow / classical / quant), backtesting with
`backtesting.py`, forward testing, trade planning (entry / stop / targets / confluence) and portfolio management.

> Status: **Phase 0, scaffold only.** See `vault/00-System/Roadmap.md`.

## Quick start
**Only the app:** double-click **`Lemma.command`** in this folder. It asks before installing anything missing (Python,
Claude Code; Node.js gets its download page), signs you in to Claude, builds the Mac app for this folder and opens it.
The app runs `make api` itself on every launch. Details: `desktop/README.md`.

**The whole workspace:**
1. Unzip, double-click **`Edgewise.code-workspace`** (opens VS Code), accept the recommended extensions.
2. In Claude Code (VS Code), say **`run all`**, or in the terminal: `make run-all`.
   It installs everything, runs 88 tests, does a demo + real-data backtest, and links the private GitHub repo.
3. Read **`TODO.md`** (your list) and `vault/00-System/Dev Mode.md` (how ideas ⇄ Claude ⇄ app connect).

### Build a strategy in 3 commands
```bash
make strategy name="London Sweep FVG"                 # or in Claude Code: /new-strategy <your rules in words>
#   edit strategies/london-sweep-fvg.yaml  (rules, confluences, stop, target; see docs/strategy-dsl.md)
make backtest s=strategies/london-sweep-fvg.yaml      # IS / OOS / 2× costs + gates → vault report
```
Open `vault/` in Obsidian (**Open folder as vault**). Then go to Settings → Core plugins → Templates →
Template folder location = `_templates`.

## How it is organised
| You want to… | Edit |
|---|---|
| Change how a bot thinks | `agents/<bot>/prompt.md` |
| Change a subagent's job, model or tools | `agents/<bot>/subagents/<name>.md` |
| Add or remove subagents, or reorder a bot's steps | `agents/<bot>/agent.yaml` |
| Change a multi-bot pipeline | `workflows/<name>.yaml` |
| Add a data source or capability | `config/tools.yaml` + code in `src/edgewise/` |
| Change risk limits or backtest pass/fail gates | `config/risk.yaml` |
| Change screener presets | `config/screens.yaml` |

Run `make map` after every change. It validates references and regenerates:
- **Agent Canvas** (`docs/agent-canvas.html`, or `make canvas`): n8n-style node graph of every bot and workflow.
  Click a node for its prompt, model and tools; "Edit in VS Code" opens the file.
- **Agent Map** (`vault/00-System/Agent Map.md`): Mermaid version that renders inside Obsidian.

## Bots
`research` · `news` · `insider` · `screener` · `backtest` · `trade-planner` · `portfolio` · `strategy-lab`.
Each bot runs its own subagents; workflows chain them. The full map is in the vault.

## Agents on your Claude subscription
Bots run through Claude Code (`claude -p`) on your Pro/Max login, with no API key (D-008, personal use only):
`make agent bot=research task="Deep dive IDX:BBRI"` (`dry=1` shows the exact command). They're also available
as Claude Code subagents in VS Code after `make sync-claude`.

## Safety
Live execution is disabled by design. Exchange and broker keys should be **read-only**. Outputs are
decision support, not financial advice. Backtests overfit easily, so trust only out-of-sample and forward-test results.
