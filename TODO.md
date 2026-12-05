# Rassam's list

What's on **you** (Claude tracks build work on the [Dev Board](vault/00-System/Dev%20Board.md)).
Tick items as you go; say `/next` in Claude Code to get the next build step.

## Today (~20 min)
- [ ] Unzip, open `Edgewise.code-workspace` in VS Code, accept recommended extensions
- [ ] Say **run all** to Claude Code (or `make run-all`), then handle anything under "Needs you"
- [ ] Open `vault/` in Obsidian, read `Home` → `Dev Mode`
- [ ] `make canvas`: look at your bots; tweak a prompt or model in `agents/` and watch it update with `make dev`

## This week
- [x] Get the free LSE Data key and put `LSE_API_KEY` in `.env` (steps in `RUN_ALL.md`, D-170)
- [ ] Write your first real strategy: `/new-strategy <describe your rules and confluences>` → `/backtest`
- [ ] Set `config/risk.yaml` (risk per trade, buckets, gates) and broker fees in `config/markets.yaml`
- [ ] Put your real watchlists in `config/markets.yaml`
- [ ] Dump ideas into `vault/05-Inbox/Ideas.md` (or `/idea …`) whenever they come

## Decisions waiting for you (vault/90-Decisions/Decision Log.md)
- [ ] D-003 TradingView integration approach (webhook plan?)
- [ ] D-004 UI stack (React + Vite + React Flow + Lightweight Charts proposed)
- [ ] Which paid data, if any, after Phase 1 (`vault/80-Data-Sources/Data Sources.md`)

## Later (your design work)
- [ ] UI design with impeccable and other design skills: unique, not like `ui/references/avoid/`
- [ ] Pixel-art sprite for each bot → `ui/assets/bots/<bot-id>.png` (brief in `ui/assets/bots/README.md`)
