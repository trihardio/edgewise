# Lemma

Rassam's trading platform: IDX stocks, US stocks, crypto, forex and commodities. The app, its code (package `src/lemma`)
and its GitHub repo are called **Lemma**. Old records still say Edgewise, its first name, and so does the project folder until Rassam runs
`scripts/rename_folder.sh`. The job is to make him money: find strategies that earn after costs, prove them on paper, and show him what to do
in words a friend would understand.

## Where it stands (2026-12-25)
- The machine is built: data, backtests, screeners, briefs, bots, paper trading, a web and desktop app. **The edge is the bottleneck.**
- **Rounds 19 to 23 put 76 accounts on paper** (25, 18, 14, 10 and 9), one for each strategy (`src/lemma/forwardtest/round19.py` to `round23.py`,
  D-220, D-234, D-241, D-247, D-252), and one more runs on Rassam's Mac only (Taiwan Sales, publication day, D-242). What matters now is whether they earn there. Compare them with the reviewer's numbers in `vault/30-Research/2026-12-22 Strategies round 19.md`,
  `2026-12-23 Strategies round 20.md`, `2026-12-24 Strategies round 21.md`, `2026-12-25 Strategies round 22.md` and `2026-12-25 Strategies round 23.md`.
- **Every account has a pass line and a drop line,** written before its results and shown in the Strategy Tester (`config/paper_rules.yaml`), checked on 31 March, 30 June and 31 December 2027. The whole account is
  planned at about 21.7% a year (aggressive), and 10.2% with half the edge; the card "The Whole Plan" adds its six accounts up every day.
- The older paper accounts are down: crypto -4.7%, IDX -5.8% over about 300 closed trades. IDX lost on setups its own strategies had
  refused, crypto on fees.
- Dated work: evening of 30 December 2026 (Quarter Opener decides), 1 to 4 January 2027 (IDX price limits, two yearly picks, Fix Clock and Small Coin Carry best five pick again, new shares for The Whole Plan), 11 January (Taiwan Sales decides),
  before March 2027 (build the Report Vote Book), 16 March (new list of commodity picks), 31 March 2027 (refit the ML models), 1 July 2027 (Big Money Lean picks again, the venues of its OKX
  version, and the band of Lean All Exchanges), last days of December 2027 (Auction Clock, Crowd Clock, Calm in Bulls and the IDX do-not-hold list pick for 2028), January 2028 (four round 22 accounts and six of round 23 pick again). See the `STATE.md` of `scripts/research/round19/`, `round20/`, `round21/`, `round22/` and `round23/`.
- Newer state: `vault/00-System/Start Here.md`.

## What 23 rounds taught
Lessons, not bans. Rassam wants strategy work free (D-221): no caps on ideas, versions, parameters or subagents, and no win-rate or R:R bar.
Retry a dead idea when something is really different: new data, a new use, a new market.
- **Regime beats entry.** The same IDX breakout earns when most stocks are rising and loses when few are. Decide when to be in
  the market before polishing the trigger.
- **Look past chart patterns.** The best result came from flow and funding across many coins, hedged. Entry patterns on one chart
  mostly matched random entries.
- **Small moves lose to costs.** Work out the average move against the round trip first; most intraday ideas end there.
- **A few big winners pay for everything.** Raising the win rate usually lowered the return. Protect the runners.
- **Resting orders fill on the losers** and miss the trades that run.
- **Today's lists flatter.** Use the coins and stocks that existed on that date, dead ones included.
- **Big searches find luck.** Count independent days or events, not trades: one 87% win rate came from 8 days.
- **A list of what not to hold beats another entry rule.** Dropping coins that are dear to borrow or about to release supply, and IDX stocks whose directors just sold,
  improved books that already ran, by about 1 to 3 points a year.
- **The start day is a hidden setting.** Average a rule that acts every few days over all its possible start days; one "gain" of 2 points was only that.
- **Average the versions instead of picking one each January.** New-venue Fade made 17.9% a year that way against 8.9%, Crash Net 27.4% against 20.4%. Put them in one account: pots refilled
  every night flatter.
- **Judge a book by what it adds to the whole account.** Two US books that use money lying idle by day added nearly all of round 23's gain; richer coin books added nothing.
- **Trade only to the edge of the band.** It cuts orders and keeps the return.
- Leverage and sizing are worth using, but compare at equal risk, and compare quiet strategies with Treasury bills.

## Ground rules: what makes a result true
A backtest that breaks one of these is wrong, however good it looks.
1. A signal uses only data known at that moment, and fills later at a price that was really available.
2. Fees, slippage, funding, IDX lots, ticks and price-limit locks are charged.
3. Report the number of versions tried, the years that chose the winner, and the years that did not.
4. Check a new data source by year before trusting it: flat bars, zero prices, jumps, missing names.
5. Someone who did not build it rebuilds a claim before it goes on paper. Of round 19's 28 claims, 9 came out weaker and 1 broke; of round 20's 25, 11 and 2; of round 21's 27, 5 and 0; of round 22's 33, 9 and 0; of round 23's 26, 11 and 0.

Tell Rassam the plain result, good or bad, with the number. Never call something profitable because a backtest says so.
When a round finds nothing, say what changes next; "nothing passed" alone does not help him.

## Working here
- **Search before you build or test:** `PYTHONPATH=src .venv/bin/python -m lemma recall "words"` covers notes, tests, decisions and old
  chats. The research ledgers in `vault/30-Research/` list every idea tried. Graphify answers questions about code structure as of
  the last push.
- **Do exactly what he asked, all of it.** Take the sensible default and say so; ask only when the answer changes the work.
- **The repo is public.** No home-folder path, account name or private figure in any file: write paths from the project folder. The release check refuses the first two (D-246).
- **Orders are paper only.** Real orders need Rassam's own change to `config/settings.yaml`. Secrets stay in `.env`.
- **Paper ledgers in `data/portfolio/` are his record.** Read them freely; only the app and the bots write them. Tests must not touch them.
- **Bots and agent teams use his Claude plan.** Say how big a run is before starting one he did not ask for.
- **Other Claude tabs may be editing this folder.** Check `git status` and `ListAgents` when a file changes under you. Commit and push
  only when he asks.
- The Mac has 8 GB of memory: load only the columns and dates needed. Heavy jobs (research scripts, batch, improve, the full test suite,
  the UI build) go through `.venv/bin/python scripts/heavy.py <command>`: two big ones run at once across all tabs, the rest wait. A hook
  sends back the ones that skip it. Use subagents inside one tab rather than more tabs.
- Code and UI work can run in a cloud session (D-224), which sees only what is pushed to GitHub, without `data/`, `.env` or market feeds. There
  (`CLAUDE_CODE_REMOTE=true`) set up first: `python3 -m venv .venv && .venv/bin/pip install -e '.[all,dev]'`, and `npm --prefix ui ci`.
- Write down what lasts: a decision in `vault/90-Decisions/Decision Log.md` (check the top number first), a tested idea in its ledger,
  failures included. Never delete Rassam's own text.

## Map
| Path | What |
|---|---|
| `strategies/*.yaml` | Rules in our own language, `docs/strategy-dsl.md`. The reasons are in `vault/10-Strategies/Strategies/` |
| `src/lemma/backtest/`, `strategies/`, `ta/` | Engine, grades, rule language, detectors |
| `src/lemma/forwardtest/` | Paper broker and bots. A rule the scan cannot express gets its own module and ledger, like `flow_book.py` |
| `src/lemma/data/`, `screener/`, `brief/`, `quant/`, `research/` | Feeds, scans, daily and weekly briefs, models, stock and coin analysis |
| `src/lemma/api/app.py`, `ui/` | Backend (`docs/api.md`) and React app. Read `ui/DESIGN.md` before touching a screen |
| `agents/`, `workflows/`, `config/tools.yaml` | Bots, their pipelines and their tools |
| `config/risk.yaml`, `markets.yaml`, `settings.yaml` | Limits and gates, costs, app settings |
| `scripts/research/` | One folder a round. Reuse its loaders and simulators |

Symbols look like `IDX:BBRI`, `NASDAQ:AAPL`, `BINANCE:BTCUSDT`, `COMEX:GC1!`; in file names `:` becomes `-`. Store times in UTC. The code
also ships on Windows: no Mac-only imports, and read and write text as UTF-8.

## Commands
```
make help                                          every command
make validate|backtest|improve s=strategies/x.yaml symbol=… tf=…
make batch s=strategies/x.yaml universe=…          one strategy over many stocks or coins
make map && make sync-claude                       after changing agents, workflows or tools
make check, make test                              before calling work done; run the related test files first
make app-check                                     after work on a screen, a feed or a paper account: opens every screen, finds stopped accounts (reads only)
make api-reload                                    load backend changes into the running app on :8000
make ui-build                                      put UI changes into the app; one build at a time
```
Port 8000 is the app Rassam is using. Reload it, never kill it. Rule files and scan code reach it without a
reload, so a half-finished edit there is live at once.

## His one-word commands
**obvault**, **saveall** and **release** are described in `vault/00-System/Trigger Words.md`; read it when he types one. **run all** means
`RUN_ALL.md`. **stop** means save progress and halt everything; **start** means continue. When he says he is going to sleep, ask
nothing, take the option you would recommend, finish, and list your choices.

The earlier versions of this file are in `docs/archive/pre-strip-2026-12-22/`. The long bot prompts are back; only the Strategy Lab's and
the optimizer's limits stayed out (D-221).
