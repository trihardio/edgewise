# Working on the code

For people who want to change Lemma, not only use it. To download and use the app, read the [README](../README.md).

## Run it from this folder (Mac, about 10 minutes)
1. **Get the folder.** On GitHub press **Code → Download ZIP** and unzip it, or run
   `git clone https://github.com/trihardio/edgewise.git`.
2. **Double-click `Lemma.command`.** If macOS blocks it, open **System Settings → Privacy & Security**, scroll down and press
   **Open Anyway**.
3. **Say yes to what it asks.** Before it installs anything, it asks:
   - **Python 3.13**, installed with uv.
   - **Claude Code**: Anthropic's installer, then a sign-in to your Claude account in the browser.
   - **Apple's command-line tools**: macOS opens its own installer.
   - **Node.js**: it opens the download page. Install the LTS version, then double-click `Lemma.command` again.

   It then builds the app and opens **Lemma**. In a browser, the same app is at **http://127.0.0.1:8000/**.

Something wrong? Run `make doctor` in Terminal from the folder. More on the Mac app and the downloads: [desktop/README.md](../desktop/README.md).

> Status: the app is called **Lemma** (D-086). Paper trading and forward tests run; live execution is off.
> Build order: `vault/00-System/Roadmap.md` · work in progress: `vault/00-System/Dev Board.md`.

## The full workspace (for development)
1. Double-click **`Edgewise.code-workspace`** (it opens VS Code) and accept the recommended extensions.
2. In Claude Code (VS Code), say **`run all`**, or in the terminal run `make run-all`.
   It installs everything, runs the test suite (about 2,300 tests), does a demo backtest and a real-data
   backtest, and links the GitHub repo.
3. Read **`TODO.md`** (your list) and `vault/00-System/Dev Mode.md` (how ideas, Claude and the app connect).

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
| Add a data source or capability | `config/tools.yaml` + code in `src/lemma/` |
| Change risk limits or backtest pass/fail gates | `config/risk.yaml` |
| Change screener presets | `config/screens.yaml` |

Run `make map` after every change. It validates references and regenerates:
- **Agent Canvas** (`docs/agent-canvas.html`, or `make canvas`): n8n-style node graph of every bot and workflow.
  Click a node for its prompt, model and tools; "Edit in VS Code" opens the file.
- **Agent Map** (`vault/00-System/Agent Map.md`): Mermaid version that renders inside Obsidian.

## Project memory
`make memory` indexes every note, backtest, research file and past Claude chat on this Mac, and writes
`vault/00-System/Start Here.md`, the short page a new Claude chat reads first. Then
`PYTHONPATH=src .venv/bin/python -m lemma recall "words"` finds anything in it, with no AI. The index holds chat text, so it stays in
`data/cache/` and is never committed.

## Bots
`research` · `news` · `insider` · `screener` · `backtest` · `trade-planner` · `portfolio` · `strategy-lab` · `world` ·
`average-down` · `pump-review` · `lemma` (Pip, the chat button: `agents/lemma/`, D-202).
Each bot runs its own subagents; workflows chain them. The full map is in the vault.

## Agents on your Claude subscription
Bots run through Claude Code (`claude -p`) on your Pro/Max login, with no API key (D-008, personal use only):
`make agent bot=research task="Deep dive IDX:BBRI"` (`dry=1` shows the exact command). They're also available
as Claude Code subagents in VS Code after `make sync-claude`.

## Forward testing (paper only)
`src/lemma/forwardtest/` holds the paper broker and two forward bots, crypto and IDX. While **Play** is on in the
Screener, they trade its setups on paper, from strategies marked `forward-testing` or `live` and deliberate paper tests
only (D-211).
- Strategies that have not passed their gates but earned a trial run as **paper-route tests** (D-188): every signal at
  0.25% risk, stopped at −5R or after 30 trades below 0R. Promotion is flagged, never automatic.
- The Crypto Flow Book, which passed its unseen years, runs from `flow_book.py` with its own account (D-208).
- Trend on major coins, unpassed, runs from `trend_book.py` with its own account (D-217).
- The strategies that survived research rounds 19 and 20 each have their own account, listed in `round19.py` and `round20.py` (D-220, D-234). They share
  `stock_book.py` (stocks), `flow_book.py` (coins) and `idx_panel.py` (IDX prices).
- Two paper-route tests run as their own modules: the V36 BTC/ETH option condor (`options.py`, D-190) and LIT NQ
  (`lit_nq.py`, D-198). LIT NQ is judged each evening from LSE Data 1m bars.
- Results: the bots' trades are in the forward-test brief. `GET /api/forward-bot` gives the rest: `books` (rounds 19 and 20), `options`, `lit_nq`,
  `flow_book` and `trend_book`.

## Safety
Live execution is disabled by design. Exchange and broker keys should be **read-only**. Outputs are
decision support, not financial advice. Backtests overfit easily, so trust only out-of-sample and forward-test results.
