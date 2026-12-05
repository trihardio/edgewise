---
name: new-strategy
description: Turn a strategy described in words (rules, confluences, entries, stops, targets) into an Edgewise strategy YAML plus vault spec note, validated and ready to backtest.
argument-hint: [describe the strategy: market, timeframe, rules, confluences, stop, target]
---

Rassam's idea: $ARGUMENTS

1. Read `docs/strategy-dsl.md` (all 85 functions) and the relevant MOCs: `vault/10-Strategies/ICT.md`,
   `SMC.md`, `Orderflow.md`, `Indicators.md`, `Other Frameworks.md`.
2. Restate the idea as a numbered rule list. If something essential is missing (market, timeframe,
   direction, stop logic), ask **one** short question; otherwise pick a sensible default and say so.
3. `make strategy name="<Short Name>"` → edit the new `strategies/<slug>.yaml`:
   - each of his rules → one line under `rules:` (hard requirements)
   - "nice to have" evidence → `confluences.items` with weights and a `min_score`
   - stops/targets in `exit:`, and managed exits in `exit.manage` (partial TPs, break-even, SL+, early take-profit):
     Rassam wants these tested on every strategy, beside the version without them, and chosen on design data only;
     sizing in `risk:`; correct `market:` so costs and lots apply
   - comment every line with the plain-English rule it encodes
4. If a rule can't be expressed with the DSL, say so, use the closest honest proxy (comment `# PROXY:`),
   and add a feature card to `vault/00-System/Dev Board.md` → Inbox.
5. Fill the vault note `vault/10-Strategies/Strategies/<Name>.md`: edge hypothesis, concepts used ([[links]]),
   rules in words, known weaknesses. Run the edge-critic checklist (`agents/strategy-lab/subagents/edge-critic.md`).
6. `make validate s=strategies/<slug>.yaml symbol=SYNTH:test`, then on a real symbol. Fix until ✓.
   Then `python -m edgewise concepts`: a `[WARNING]` means a rule uses an idea the vault measured as failing in this
   market; say so to Rassam before the backtest. `python -m edgewise concepts --link` adds the concept links to the note.
7. End with the exact backtest command, and offer to run `/backtest` now.
