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

## D-010 · Terminal UI v1 and Mac desktop app
**accepted** · 2026-11-23
Rassam asked for the terminal UI and a Mac app on 2026-11-23, which is the "until asked" in [[#D-007 · Visual design is Rassam's; avoid template terminal looks|D-007]].
- **Stack:** the D-004 proposal is accepted for what was built: React + TypeScript (Vite) in `ui/`, TradingView
  Lightweight Charts, FastAPI backend (`src/edgewise/api/app.py`, contract in `docs/api.md`). React Flow and the
  Agent Studio are not built yet.
- **Desktop:** an Electron shell in `desktop/` starts the backend itself and opens the UI in its own window. It runs
  the code in this repo folder (personal app, one Mac, not signed).
- **First version:** Chart + watchlist, Tests (backtests), Plan (trade planner), Desk (run the bots). Portfolio, news,
  insider, screener and Agent Studio screens come later.
- **Look:** "Two-Block Print", chosen by Rassam from three options: indigo grounds, two inks (pastel red and celadon),
  M PLUS 1 type, round seals that fill for each test passed. Contract in `.impeccable/surfaces/ui-src-app-tsx.md`,
  system in `DESIGN.md`. The pictures in `ui/references/avoid/` stay "function only, not the look".
- **Unchanged:** live execution stays off (D-005). No screen has a control that sends an order.
- **Open:** the product name. Rassam dislikes "Edgewise"; it is read from `config/settings.yaml → app.name`.

## D-011 · Terminal look follows TradingView; Home, Heatmap and a pixel-art Desk
**accepted** · 2026-11-23
Rassam, 2026-11-23: the v1 look "looks terrible", the dark blue is "not dark enough", the font is "terrible";
switch to TradingView's normal colour scheme, mimic TradingView's whole chart setup, add a Home page in front of
the chart, a heatmap for US / IDX / crypto, a Desk with the bots as pixel-art people and a workflow map, and his
Claude plan usage in the bottom-left of the sidebar (ported from Lectern). This replaces the look in
[[#D-010 · Terminal UI v1 and Mac desktop app|D-010]] ("Two-Block Print") and the pastel-red brand commitment in `PRODUCT.md`.
- **Colours:** TradingView's current dark theme, measured on 2026-11-23 from TradingView's own dark chart widget
  (`ui/references/tradingview/01-dark-widget-chart.png`): black panes, up `#089981`, down `#F23645`, text
  `#DBDBDB` / `#B8B8B8`. Signed-out visitors only get TradingView's light chart page, so its dark page chrome could
  not be read directly; the in-between greys are marked "derived" in `ui/src/styles/tokens.css`. Accent: TradingView blue.
- **Type:** TradingView's own font stack (measured on tradingview.com/chart): `-apple-system, BlinkMacSystemFont,
  "Trebuchet MS", Roboto, Ubuntu, sans-serif`, 14px body, tabular digits. M PLUS 1 removed.
- **Layout:** chart screen copies TradingView Supercharts (38px top toolbar, 52px drawing toolbar, 300px widget
  panel + 46px icon strip, date-range bar, 4px gaps). Other screens: site header + 52px sidebar.
- **Chart library:** still Lightweight Charts 5.3. TradingView's full Advanced Charts library is a separate licensed
  product and is not used; drawing tools are our own (series primitives) and only working tools are shown.
- **New data routes** (built by the backend session): `/api/agent-map`, `/api/heatmap`, `/api/usage`.
- **Unchanged:** live execution stays off (D-005); TradingView's Buy/Sell, Trade panel and order hotkeys are left out.
- **Superseded:** "must not look like the generic exchange terminals" in `PRODUCT.md` / D-007 for the chart screen;
  Rassam asked for TradingView's layout. The rejected card-dashboard and cute-robot looks stay rejected.

## D-012 · Look reworked: the previous design, darker, tinted pastel red
**accepted** · 2026-11-23
Rassam, 2026-11-23: "i honestly think the previous design was better, redesign with impeccable … and rework it",
then "rework, and build on it … with a color scheme too - tint of pastel red". This replaces the look in
[[#D-011 · Terminal look follows TradingView; Home, Heatmap and a pixel-art Desk|D-011]] and keeps everything D-011 built.
- **Kept from D-011:** every screen and behaviour (Home, Supercharts-style Chart, Heatmap, Strategy Tester, Trade Plan,
  Desk and workflow map, Claude usage ring), the system font (the v1 font was rejected), and the chart pane in Rassam's
  own TradingView colours (`config/tradingview/settings-snapshot-2026-11-23.json`).
- **Back from D-010 ("Two-Block Print"):** flat panels split by hairlines instead of grey gaps, round evidence seals
  (pastel ring until passed, celadon stamp once passed), the pastel-red brand seal, the current section as a solid
  pastel block, one large figure per panel.
- **New:** a warm near-black ground with a trace of pastel red (darker than v1's navy, which was "not dark enough"),
  pastel red `#f2a7a3` replaces TradingView blue as the one brand and action colour. Tokens in `ui/src/styles/tokens.css`,
  contract in `.impeccable/surfaces/ui-src-app-tsx.md`, system in `DESIGN.md`.
- **Unchanged:** live execution stays off (D-005).

## D-013 · Working rules and trigger words ported from Lectern; user name is Rassam
**accepted** · 2026-11-23
Rassam asked for the useful parts of the Lectern project to carry over. Written in [[Trigger Words]], with short versions in
`CLAUDE.md` and in the shared memory folder. Choices Claude made, so they can be undone:
- **"release"** is adapted: Lectern's version bump and DMG build do not exist here, so it means commit the whole tree and push
  `main` after `make check` and `make test` pass. Confirm with Rassam the first time it is used.
- **"obvault"** has no `Sessions/` note here; the Dev Board and this log carry that role.
- **"im going to sleep"** drops Lectern's "3 to 5 UI versions" part, because Rassam designs the UI (D-007).
- The user's name is **Rassam**, not Rassam. Older notes still say "Rassam"; they were left as they are.
- A status-bar meter for the Claude 5-hour and weekly limits was installed in VS Code (`rassam.claude-usage-bar`). It reads
  the usage cache Claude Code keeps in `~/.claude.json`, so it needs no sign-in and makes no network call.

## D-014 · Desk is monochrome and animated; TradingView setup copied once, never read at runtime
**accepted** · 2026-11-23
- **Desk scene:** Rassam called the synthwave scene "horrible" and asked for "less colours, more minimalist, business
  serious", after a reference picture (ASCII landscape, one pixel sprite). The Desk is now an animated ASCII landscape in
  greys (`ui/src/desk/AsciiBackdrop.tsx`): code-character rain and shimmer at 12 fps, static under reduced motion, paused
  when hidden; bots keep their pixel sprites in a muted palette. The app-wide tint (D-012) stays out of the scene.
- **TradingView:** Rassam is on TradingView's free plan and asked to stop pulling from it. His settings, favourite drawings
  and intervals, watchlists and favourite indicators were exported once to `config/tradingview/` (README there). Edgewise
  copies that setup on its own free stack (Lightweight Charts, Yahoo / Binance data). The TradingView MCP stays installed
  but no Edgewise feature depends on it. Community indicators (LuxAlgo etc.) are not copied; free equivalents come from
  Edgewise's own ICT/SMC detectors later.
- **Usage:** live data features refresh once a minute and use no AI at runtime; build work uses the cheapest model that can
  do the job when Rassam asks for it (the movers ticker: Haiku).

## D-015 · Backend data routes and the Mac app shell (built 2026-11-23)
**accepted** · 2026-11-23
Choices made while building the API and the desktop shell, with their reasons:
- **Heatmap universes are dated files that name their source**, never lists from memory: S&P 500 from the GitHub
  dataset, LQ45 from Indonesian Wikipedia (`config/universe/`, refreshed by `scripts/update_universe.py`). A built map is
  fresh for 15 min, then served stale while it rebuilds, because the first US build takes over a minute.
- **Crypto "is it a coin" uses Binance's own asset tags** (bStocks, tCommodities, stablecoin) with a hand-kept fallback,
  because the documented API carries no asset type.
- **`/api/usage` ports Lectern's Claude reader**: it never refreshes or writes the sign-in, and the token never reaches a
  response; missing windows are null, not zero.
- **`/api/agent-map` reuses `build_payload` from `scripts/agent_canvas.py`**, so the canvas and the Desk map cannot drift.
- **The Mac app asks for port 47615 every launch**, because the UI keeps plans and watchlists in browser storage, which is
  tied to the port. It starts its own backend and kills only the process group it spawned.
- **`make setup` falls back to a uv-managed Python** (`uv python find --system '>=3.11,<3.14'`), because the Mac's
  `python3` is 3.9.6. 3.14 is untested.

## D-017 · Strategy research loop: improver + Strategy Lab, kill rules set before testing
**accepted** · 2026-11-23 · first written as a second "D-015" by mistake; renumbered 2026-11-24
Rassam asked for bots that improve strategies and new ICT/SMC strategies ("go + bot").
- **Loop:** `make improve s=…` (no AI) tunes `params:` on the first 70% of bars, picks the best *plateau*, then judges
  it on out-of-sample, 2× costs, risk.yaml gates, a 4-fold anchored walk-forward and a 2,000-run Monte Carlo
  (`src/edgewise/backtest/improve.py`). The Strategy Lab bot (`make agent … model=sonnet`) reads the reports and
  proposes at most 3 DSL rule changes per strategy, each with a falsification test and a kill rule written before the
  test. Proposals go into variant specs (`*-v2.yaml`) and back through the improver.
- **Round 1 (2026-11-23):** 4 new strategies (ICT Sweep CISD POI, SMC SR Flip POI, Breakout Retest Discount, ICT
  Silver Bullet). Tuned v1: all negative out-of-sample except Breakout Retest (+0.07R, 39 trades). After the bot's
  proposals, v2: ICT Sweep +0.02R (106), SR Flip −0.06R (51), Breakout Retest pooled BTC/ETH/SOL +0.04R (96),
  Silver Bullet +0.05R (31). **None passes the gates; none meets its own kill rule**, so none is called profitable.
- **Why it is hard here:** at the placeholder 0.1% taker fee, round trips cost 0.12–0.27R on intraday ICT stops;
  pre-cost edges were near zero. Real fee tier (and spot vs perps, with funding not yet modelled) decides a lot.
- **Rules kept:** no further tuning on the same BTC data for these specs (that is how overfitting starts). Next
  tests use new data (other symbols, later dates) or new rules from the bot, each with a kill rule set first.


## D-016 · Desk answers open in a report window with charts (2026-11-24)
- **Decision:** a Desk run asks the bot for Markdown plus one ```` ```edgewise ```` JSON block (format and rules:
  `agents/_desk/report.md`, appended to the system prompt only on Desk runs, `claude_cli.run_bot(..., report=True)`;
  `make agent` output is unchanged). The UI draws the block as a report window: verdict and headline, stat tiles, a
  real candle chart with the levels (candles from `/api/candles`, never from the model), bar comparisons with a
  reference mark, a score breakdown and a checklist, then the written answer.
- **Why:** answers were walls of text in a narrow panel, and the old renderer showed tables, nested lists and
  "Insight" boxes as raw characters. Charts need numbers, and prose does not reliably carry them.
- **Guard rails:** the block comes from a model, so `ui/src/desk/answer.ts` validates every field (types, ranges,
  symbol pattern, timeframe list, item caps) and drops anything malformed. Invalid JSON shows the written answer with
  a note. The prompt tells bots to include only measured numbers and to leave a key out rather than guess.

## D-018 · Home copies Stockbit's layout, on free data only (2026-11-24)
**accepted** · Rassam: "copy the stockbit app ui, and improve on it for the home page", then "replace the orderbook
and other stuff thats not publicly available or free change it to something else some other data".
- **Layout:** watchlist (left, two-line rows, session state per market) · chart of the selected symbol with a
  timeframe switch, and tabs for trade plans, strategy tests and the Desk (centre) · quote panel (right).
- **Replaced, because it needs a paid feed:** order book → a ladder of key levels from daily bars (day, previous day,
  5/20-day and 52-week highs and lows, confirmed swing points); running trade → the last 10 sessions; foreign
  buy/sell and trade frequency → gap, range, ATR, ATR % and relative volume. Value traded is an estimate
  (volume × typical price), labelled "≈". Source: `GET /api/snapshot`, cached 60 s, refreshed once a minute.
- **Added:** IDX ARA/ARB from the BEI bands in `config/markets.yaml` (no longer VERIFY), showing the next session's
  limits when IDX is closed; a 52-week range bar. Checked against Stockbit's own BBCA panel: Open, High, Low, Prev,
  Lot 2.01M, Val 1.13T, ARA 6,800, ARB 5,300 all match.
- **Buy button → "Plan this trade"**: live execution stays off, so the panel opens the trade planner and sends nothing.

## D-020 · Monte Carlo tab in the Strategy Tester (2026-11-24)
**accepted** · Rassam: "create the monte carlo visuals for backtests", with two reference screenshots (a TradingView
price Monte Carlo: dot cloud, histogram, path fan; and a drawdown-from-peak chart with limit lines and "% of
reshuffled paths hit the max loss limit"), then "add this beside the montecarlo visualisation, recap of the backtested trades".
- **Method = the gate's method.** Trade R values resampled with replacement, 2,000 runs, seed 11, equity compounds the
  spec's `risk_per_trade_pct` per 1R (`src/edgewise/backtest/montecarlo.py`, shared with `improve.py`). Why: the screen must
  show the same number the `monte_carlo_dd95_max_pct` gate judges. Checked: SOL v2 tuned gives 0.8% / 1.8% / 10.2%,
  identical to its improve report. The second reference shuffles without replacement; ours does not, and says so on screen.
- **Limits are the ones in `config/risk.yaml`**, not account sizes: 15% drawdown halt, 25% backtest gate, 35% Monte Carlo
  limit. Each tile is the share of all 2,000 runs whose max drawdown reached it.
- **Dropped "rank of the real final return".** A bootstrap of the same trades centres on the real final return, so the rank
  sits near 50% and says nothing. Kept the drawdown rank: it measures whether the real order of wins and losses was lucky.
- **Known bias, shown on screen:** R × risk ignores the engine's position cap, so simulated drawdowns read slightly high,
  never low.
- **Computed on request** from the saved result (`GET /api/backtests/{id}/monte-carlo?scope=oos|all`), no stored copy:
  ~40 KB, under 50 ms, and it can never go stale against the saved trades.
- **First readings, all trades, share of runs reaching 15% / 25% / 35%:** ema-pullback example BTC 4h 99.9 / 96.2 / 79.6;
  [[ICT Sweep CISD POI]] v1 BTC 1h 100 / 99.2 / 89.3; [[SMC SR Flip POI]] v1 BTC 1h 99.8 / 86.6 / 59.3;
  [[ICT Silver Bullet]] v1 BTC 15m 100 / 99.7 / 73.8; ict-sweep-fvg example BTC 1h 77 / 19.1 / 0.5. Every v2 tuned
  version and [[Breakout Retest Discount]] stay at or under 10.4 / 0.2 / 0. Low drawdown is not an edge: most of
  those v2 results are still ITERATE or REJECT on the other gates.

## D-021 · Chart history pages in on scroll; drawing toolbar copies TradingView's (2026-11-24)
- **History:** the chart asks for 500 bars, which is about 16 months of daily crypto. Of the three options (switch to 1w,
  raise the bar count to 2000, or load older bars when scrolling left), Rassam chose the last. Near the first bar
  the chart fetches `/api/candles?end=<first bar>` (the 500 bars before it) and joins them on. The 30 s live refresh
  merges by time, so the bar that slides out of the live window stays in the history. An empty page means the
  history has ended: before the listing, or past yfinance's intraday limit (about 59 days for 15m, 729 for 1h/4h).
- **Toolbar:** a 1:1 copy of Rassam's TradingView left toolbar (same order, groups and dividers, 34px buttons, 28px
  icons). Tools that exist are wired; stay in drawing mode and lock drawings were added and persist. Slots with
  nothing behind them (Fibonacci, Patterns, Shapes, Text, Icons, `|✦|`) are shown disabled and say "not built yet",
  so no button pretends to work. Zoom in zooms one step per click (same as ⌘↑), not TradingView's drag-a-box.

## D-022 · Recolour: blue-black ground, red highlights (2026-11-24)
**accepted** · 2026-11-24
Rassam, 2026-11-24: "change the whole theme to a dark blue closer to black, and red highlights". This recolours the look of
[[#D-012 · Look reworked: the previous design, darker, tinted pastel red|D-012]]. Layout, type and behaviour are unchanged.
- **Grounds:** the warm near-black with a red tint became a blue-black (hue about 222 degrees), from `#04070e` (chrome) to `#0d1426`
  (raised). The chart pane background follows (`#05080f`), so the whole window is one family. The chart candle colours are
  still Rassam's TradingView ones.
- **Red:** the brand and action ink is `#ff5c6c` (was pastel `#f2a7a3`), 6.6:1 on the ground. Dark text on it is 6.6:1. Hover `#ff7d89`,
  press `#e8404f`. Market down stays `#f23645`, so the two reds are told apart by role, not by hue: the brand red is only ever
  an action or a selection, `down` is only ever market data. Up stays celadon.
- **Text:** warm bone became a cool white ramp, 5.1:1 to 16.3:1 against the ground.
- **Also changed:** Desk scene and workflow map grounds, heatmap neutral tile, the Mac window's start colour and its missing-UI page.
  Bot sprites and the workflow-map category colours were left alone.
- **Docs:** `DESIGN.md` and `.impeccable/design.json` carry the new values. `.impeccable/surfaces/ui-src-app-tsx.md` still describes the
  old look in prose and had stale hex values before this change; it needs a refresh when the UI is next designed.
- **To undo:** revert `ui/src/styles/tokens.css`, `heatmap.css`, `desk/scene.css`, `desk/map.css`, `desk/AsciiBackdrop.tsx`, `desktop/main.js`,
  `desktop/missing-ui.html` and the docs. The old values are in git history.

## D-023 · Home watchlist: add from "+", real lists, small chart per row (2026-11-24)
**accepted** · 2026-11-24
Rassam, 2026-11-24: "make me be able to add stocks and coins to the watchlist in home", then screenshots of his TradingView
crypto list and his Stockbit IDX list, "copy the small chart and % gain/loss on the side".
- **Add:** a "+" in Home's watchlist header opens the symbol search in add mode (Enter adds and selects; the chart's own
  watchlist and the existing Shift+Enter still work). Added symbols live in the app's local storage (`extraSymbols`), not in
  `config/markets.yaml`. Removing one is still done from the Chart view's watchlist.
- **Lists:** `config/markets.yaml` now holds his 12 crypto symbols (TradingView "Crypto", with each venue, `.P` for perpetuals) and
  15 IDX tickers from the Stockbit screenshots. The rows between INET and MDKA were off screen, so they are missing; the US list is
  still the placeholder. `/api/meta` and `/api/symbols` accept `VENUE:SYMBOL` entries for this.
- **Small chart:** `GET /api/sparklines` returns the latest session's 15m closes (the last bar's day in the market's own
  timezone, or the last 24 bars when that day has fewer than 8) and the previous close. Home draws them as a 56px line with a
  dashed previous-close rule, green or red by where the last close sits. A suspended stock (COAL) has no intraday data and gets
  no line. The % change and the price on the right were already there and match Stockbit's figures.
- **Layout:** the Home left column is wider (250 to 300px) to hold the chart; at 1240px and narrower the chart is hidden.
- **Limits:** the quotes and sparklines routes accept at most 50 symbols, and the lists are now 32.

## D-024 · The orchestrator bot is removed (2026-11-24)
**accepted** · 2026-11-24
Rassam, 2026-11-24: "honestly i dont think we need orchestrator bot". Deleted `agents/orchestrator/` (the router, its prompt and its
`memory-keeper` subagent). The framework is now 8 bots, 38 subagents and 5 workflows (`make check`: 0 errors, `make test`: 288 pass).
- **Workflows:** the `brief` step of the daily brief and every `record` step (which ran the memory-keeper) are gone, and the
  new-position gate no longer has an `on_fail` target. A failed gate now stops the chain.
- **What this loses:** nothing saves a workflow's result to the vault any more. The `output:` lines now say `chat` and note
  where the file used to go. To keep a result, ask Claude to save it, or say "obvault" for session notes. If a standing
  saver is wanted again, `memory-keeper` can move under another bot.
- **Also changed:** the Agent Canvas Overview now shows you → every bot (no router), the Agent Map and Canvas are regenerated,
  the Desk drops the orchestrator sprite, and `.claude/agents/edgewise/orchestrator-memory-keeper.md` is deleted.
- **Undo:** `git checkout -- agents/orchestrator` restores it, then revert the workflow and script edits.


## D-025 · Screener section: Orion Terminal's table on free data; the Screener bot moves there (2026-11-24)
**accepted** · Rassam: "make a new section on the left just for screening. copy pic attached from orionterminal …
relocate the screener bot to this · theres 3 groups again · for the crypto group i can filter by binance or bybit".
- **Crypto:** every USDT perpetual on Binance USDT-M (~520) or Bybit linear (~830), public REST, no keys. Orion's
  columns: 24h trend, price, trades 15m, change 5m / 1h / 1d, volume 1h / 1d, OI $, OI change 1h, funding per hour,
  plus VLT (1h high-low range %). Bybit candles have no trade count, so its TRD column is "—". Checked against Orion's
  screenshot: BTC OI $5.78B vs $5.77B, 24h volume $18.23B vs $18.20B.
- **IDX / US:** LQ45 or S&P 500 plus the watchlist, daily bars from Yahoo (no free intraday for 500 symbols a minute),
  so the columns are daily: change 1d / 5d / 1M, gap, volume or lots, value, RVOL, VLT (ATR %), distance to 52w high.
- **Cost:** no AI at runtime. Built on demand, refreshed per minute (crypto) or 5 minutes (stocks) only while the
  screen is open, only new candles fetched, last table kept on disk (`data/cache/screener/`). Binance ~600 of 2,400
  weight/min. Quick-filter thresholds (High Volume, OI Spike, Big Movers, High Funding, VLT; Gappers, Near 52W High)
  are Claude's defaults in `config/screener.yaml`, not Orion's.
- **Bot:** the Screener bot's figure left the Desk scene (edgewise-5b); it runs from a panel on the Screener screen
  and still appears on the workflow map, since workflows call it.
- Skipped from Orion: column chooser, custom filter builder, alerts bell, coin logos (monograms instead).

## D-026 · TradingView drawings imported; all drawing tools built; favorites bar (2026-11-24)
**accepted** · 2026-11-24
Rassam, 2026-11-24: "im still not seeing my drawings from tv", "make the greyed out tools available", and "these are my starred
drawing tools - just like tv make it draggable anywhere".
- **Import:** 450 drawings on 13 symbols are in `config/tradingview/drawings-2026-11-24.json`, served by `GET /api/tv-drawings?symbol=`
  and painted read-only under your own drawings (`chart/tvdrawings.ts`). They follow the toolbar's "hide drawings" switch.
  Not drawn: fib trend extension (4) and the long/short position boxes are drawn from their tick levels. Drawings on a symbol that was
  never on the watchlist were not exported. Times come from each drawing's saved `time_t`, not from the screen: reading them from
  a coarse timeframe had snapped them to month starts.
- **Tools:** no slot in the left toolbar is greyed out now. Fib retracement, Elliott impulse and correction, rectangle, circle,
  brush, path, text, icons (emoji), ray, horizontal ray, parallel channel and price range all draw, drag (handle or line) and delete,
  and persist per symbol (`chart/shapes.ts`, `chart/input.ts`). Look is TradingView's default (blue). There is no style dialog yet, so
  colour and width cannot be changed after drawing. A rectangle is grabbed by its border so dragging inside it still pans.
- **Favorites bar:** the 16 starred tools in your order, in a bar that floats over the chart and is dragged by its grip. The position
  and open state are remembered. The star-like button in the left toolbar shows or hides it.
- **Shared class names:** Home's watchlist rows and the Chart view's both use `.wl-row`; Home's rules are now scoped to
  `.home-open.wl-row` after they squeezed the Chart watchlist.
- **Needs you:** TradingView ends a session when the account is used elsewhere, so a refresh pull needs TradingView closed on your side.

## D-027 · The Desk shows what a running bot is doing (2026-11-24)
**accepted** · 2026-11-24
Rassam, 2026-11-24: "when a bot on the desk is analyzing, i want … a visual representation of what you are doing, so the user can see
clearly what is going on", for example "reading a text has a web crawler animation".
- **Source:** the run now uses the Claude CLI's own event stream (`--output-format stream-json --verbose`), so the view shows what the
  bot really does, not a guess. `POST /api/bots/{id}/stream` sends one JSON line per event (`docs/api.md`); `/run` is unchanged.
  Checked against a real captured run before building (tool calls, results, teammate work tagged by `parent_tool_use_id`).
- **View:** in the report window while a run goes, and kept under the answer as "What the bot did". An animation per kind of work: a
  spider crawling a web (web pages and fetched data), a magnifier sweeping results (searches), a highlight reading down a note, a beam
  scanning files, bars and a prompt (commands and backtests), lines being written (notes and the answer), a letter to a teammate,
  a checklist (planning), a gear (any other tool) and thought bubbles. Under it, every step with its detail, duration and the teammate
  that did it. The Desk's hint line shows the current step too. Motion stops with "reduce motion".
- **Privacy:** the written text is never sent to the view, only its length; details are file paths, hosts, queries and commands.
- **Not tested live:** a real paid run was not started for this (the auto-mode guard blocked it, and runs spend plan usage). Verified
  with unit tests, a real captured event sample, and the Desk driven by a scripted stream. The first real run is the final check.

## D-028 · Concept notes are measured, not asserted (2026-11-24)
- **What:** 20 concept notes in `10-Strategies/Concepts/` plus a [[Quant]] map, asked for by Rassam: orderflow (delta, CVD,
  footprint, imbalance, absorption, exhaustion, delta flow profile), volume profile, VWAP, Market Profile (TPO), Auction Market
  Theory, Elliott Wave, Fibonacci retracement, Power of Three (AMD), inducement, the Orochi framework, and probability and
  statistics, linear algebra, calculus and stochastic calculus for trading.
- **Why measured:** a claim like "price respects the 0.618" or "AMD is how up days form" is testable, so each note carries a
  number from free Binance data, made by `scripts/concept_figures.py` (figures and `numbers.json` in
  `10-Strategies/assets/concepts/`). Results that cut against the folklore are kept: no clustering at Fibonacci levels on BTC 4h,
  the AMD shape as common as random ordering, BTC's mean daily return t = 1.30.
- **Orochi:** a paid course with no public rules; the note records public claims only and maps its three questions onto
  Edgewise's own notes. It is not their method.
- **Found on the way:** Binance klines carry taker-buy volume, so real bar delta is free (the OHLCV estimate gets the sign wrong
  about 1 bar in 3); `risk.yaml → correlation` is not enforced in code. Both filed in [[Ideas]], not built: no app change was asked for.
