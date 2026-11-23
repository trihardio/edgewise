# Bot sprites (pixel art, yours to draw)

Drop a PNG named `<bot-id>.png` here and it appears on that bot's nodes in the Agent Canvas
(`make canvas`) automatically. The path is set by `avatar:` in each `agents/<bot>/agent.yaml`.

**Not** like the cute vector robots in `../../references/avoid/04-cute-vector-robots.png`: each bot is a character
with a job, not a robot mascot.

## Spec
- Pixel art, **32×32** base (or 48×48), transparent background, PNG
- Rendered with `image-rendering: pixelated`, so draw at 1× and it scales crisply
- Optional sprite sheet `<bot-id>-sheet.png`: 4 frames side by side (idle · working · done · error) for the
  future Agent Studio's live run view
- One shared palette across all bots (pick it during the UI design pass)

## Character briefs (starting points, change freely)
| File | Bot | Character idea | Prop / pose |
|---|---|---|---|
| `research.png` | Research Analyst | archivist-detective | magnifier over a stack of filings |
| `news.png` | News Desk | radio operator / town crier | antenna, ticker tape |
| `insider.png` | Insider & On-chain Desk | on-chain sleuth | trench coat, whale silhouette on a scope |
| `screener.png` | Screener | prospector | sieve panning coins and tickers |
| `backtest.png` | Quant / Backtest Desk | time-travelling scientist | hourglass, flask, rewinding chart |
| `trade-planner.png` | Trade Planner | navigator / architect | compass + blueprint with entry/stop/target lines |
| `portfolio.png` | Portfolio Manager | vault keeper | ledger and shield |
| `strategy-lab.png` | Strategy Lab | alchemist | mixing ICT/SMC/flow potions |

## Code-drawn sprites (current, 2026-11-23)
Until PNGs exist here, the Desk draws each bot from the 32×32 grids in `ui/src/desk/sprites.ts`.
`gen_sprites.py` in this folder is the drawing kit that produced them:
`python3 ui/assets/bots/gen_sprites.py ts ui/src/desk/sprites.ts` regenerates the file, and
`python3 ui/assets/bots/gen_sprites.py preview out.png` renders a contact sheet.
A PNG named `<bot-id>.png` here still wins over the code sprite (served via `/api/agent-map → avatars`).
