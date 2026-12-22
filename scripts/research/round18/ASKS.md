# Round 18: Rassam's added asks (2026-12-22, before the 10:10 start)

Read this with the round's brief.

1. **Average profit per trade of at least 1R.** Search for rules that reach it and report every candidate against it.
   `config/risk.yaml` still says `min_expectancy_r: 0.15`; it changes only on Rassam's yes. Never reach 1R by shrinking
   the stop on paper, dropping losers or starving the trade count. Show trades a year and total R a year beside it.
2. **Sudden events.** Test each one as an entry signal, and separately as protection for the strategies that already
   passed (block entry, cut size, exit early, move the stop):
   - BTC dominance moves
   - news shocks
   - market manipulation (pump and dump, spoof-like volume, wick spikes)
   - stop-loss hunts
   - liquidity sweeps ("leg sweeps" in his message means liquidity sweeps)
   - sudden liquidity loss and liquidation cascades
3. Start from what is already measured in the Crypto research ledger: A75 (stop hunt, flush, magnet), LIT-1, R15-12
   (ICT sweep, 122,052 trades, negative), and the round 10 web search on dominance and liquidations. Do not rerun those
   versions. New data or a new use (protection instead of entry) is required.
4. Fills in a shock use worse slippage than normal, and a stop can fill beyond its price. Use 1m bars where they exist.

## Notes from other tabs (2026-12-22)
- Before testing an idea, search past work: `PYTHONPATH=src .venv/bin/python -m edgewise recall "words"` (local, free).
- "Model identity question" owns the work on win rates above 65% in `scripts/research/round17/`. Check Handoff first.
- D-213 is taken. The next free number was D-214; re-read the top of the Decision Log before writing.
