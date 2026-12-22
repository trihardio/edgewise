---
type: system
tags: [system]
updated: 2026-11-23
---
# How Claude Uses This Vault

The vault is Claude's second brain for this project: what it knows, what it decided, what it tried,
and what failed. Prompts stay short because the knowledge lives here.

## What to read, by task
| Task | Read first |
|---|---|
| Any task | [[Start Here]], then `edgewise recall "words"` for the decisions and tests that touch the task (D-213) |
| Research a symbol | `20-Markets/<market>`, `30-Research/<symbol>` (if it exists), [[Data Sources]] |
| Design or change a strategy | [[ICT]] / [[SMC]] / [[Orderflow]] / [[Other Frameworks]] / [[Quant]], `10-Strategies/Concepts/*`, existing specs in `10-Strategies/Strategies` |
| Write strategy code | the strategy spec, the concept notes it links, `config/markets.yaml` |
| Backtest | the spec, [[Data Sources]], `config/risk.yaml → backtest_gates` |
| Trade plan | [[Portfolio Rules]], `30-Research/<symbol>`, recent `50-Journal/Trades` (behaviour patterns) |
| Portfolio review | `60-Portfolio/*`, `50-Journal/*` |
| Change the agent framework | `agents/README.md`, the bot's part of [[Agent Map]] (search it, it is 35,000 tokens) |

## Writing rules
1. **One idea per note.** Link with `[[wikilinks]]`; prefer linking over repeating.
2. **Use the templates** in `_templates/`.
3. **Frontmatter on every note:**
   - `type`: concept | strategy | research | backtest | plan | trade | review | decision | moc | system | market
   - `status`: stub | draft | reviewed (concepts) · idea | spec | backtesting | rejected | forward-testing | live | retired (strategies)
   - `tags`, `updated: YYYY-MM-DD`, `source: claude | user`
4. **Never delete Rassam's text.** Add under a dated heading or propose the change in a `> [!question]` callout.
5. **Record failures.** Rejected strategies and wrong theses are knowledge. Keep them with the reason.
6. **Mark uncertainty.** Unverified facts get `(unverified)`; anything market-structure related that can change (fees, hours, rules) gets a source and date.
7. **File names:** no `:`. Use `IDX-BBRI`, `NASDAQ-NVDA`, `BINANCE-SOLUSDT`, or the coin ticker. Backtests: `YYYY-MM-DD <Strategy> <Symbol> <TF>`.

8. **Wire new market knowledge (added 2026-11-26, D-069).** A new concept, market, data-source note or study is not
   finished until the bots that should use it list it under `knowledge:` with its use (method | context | sizing |
   evidence | source) and `make map` shows no "market knowledge no agent reads" warning. A note with no measured edge
   is `context`. A Claude Code hook reminds you when you write one.

9. **Encode what a note measured (added 2026-12-05, D-169).** When a concept note states a result for a market (it
   holds, it fails, it is inconclusive, or it was not tested), add a row to `config/evidence.yaml` with the note's own
   sentence as `quote`. `tests/test_concepts.py` checks the quote is in the note word for word. Link the row to a
   library idea (`concepts:`) only when it tests the same claim as that idea's reading: a linked "fails" flags every
   running strategy that uses it. A result never carries to another market.

## Strategy lifecycle
`idea → spec → backtesting → rejected | forward-testing → live → retired`
Moving to `forward-testing` requires passing `backtest_gates`. Moving to `live` requires passing
`forward_test_gates` **and** Rassam's explicit decision (logged in [[Decision Log]]).

## Concept notes: required sections
Definition · **Objective detection rule** (how code detects it) · Parameters · Variants and where schools
disagree · Pitfalls (lookahead, repainting) · Data required · Links to strategies that use it.
