---
name: backtest
description: Backtest an Edgewise strategy YAML, explain the verdict honestly, and propose the next iteration.
argument-hint: [strategies/file.yaml] [symbol] [timeframe]
---

Arguments: $ARGUMENTS (strategy file, optional symbol, optional timeframe)

1. Run `make backtest s=<file> [symbol=…] [tf=…]`. If data fails, try the fallback from the error message.
2. Read the generated report in `vault/40-Backtests/` and the trades CSV it names.
3. Act as the **validator** + **edge-critic** (`agents/backtest/subagents/validator.md`,
   `agents/strategy-lab/subagents/edge-critic.md`):
   - verdict and which gates failed, in plain words
   - in-sample vs out-of-sample: does the edge survive? 2× costs?
   - the 3 biggest weaknesses (exit reasons, losing streaks, regimes, too few trades)
4. Propose up to 3 concrete next iterations as YAML diffs. Each must have a reason, not curve-fitting.
   Never tune on out-of-sample results.
5. Write 2–4 bullets under "What we learned" in the report, and add a Results row + changelog line to
   the strategy's vault note.
6. Optionally `make backtest-plot s=…` for the interactive backtesting.py chart.

Never call a strategy "profitable" unless all gates pass **and** a forward test has passed.
