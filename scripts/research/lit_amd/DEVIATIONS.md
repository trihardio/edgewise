# LIT AMD research: deviations from PREREG.md (each written before the affected result was read)

## D1 · R denominator and fills beyond the stop (2026-12-13, after the first round 1 run)
- **Seen:** the first round 1 run printed FX E2_all mean R = -33,506,419 and E3_all = +56,057,753. Cause: R was divided
  by the risk at the actual fill; when the next bar opened within a tick of the stop, that risk was ~0. Separately,
  market fills that landed beyond the stop were skipped as "not trades", which drops real losers.
- **Changed (sim.py, self-tested):** R = P&L / planned risk, where planned risk = |decision close - stop| for market
  orders and |order level - stop| for limit orders (a position is sized from that before the fill). A fill already
  through the stop exits at once at the fill price and pays both fills' costs.
- **Why it is not tuning:** it was found from an impossible number, applies to every group and version, and the
  direction of the second part makes results worse, not better. Round 1 is rerun in full with it; the first run's
  numbers are discarded (they are kept in r1_run1.log only as the record of the bug).
- **Engine reconciliation** rerun after the change (the engine keeps the stop's distance from the fill; this sim keeps
  the structure stop's price, as the video does): see reconcile_engine.json.

## D2 · Fixes from the independent code review (2026-12-13, after rounds 1-2, before any validation read)
The Opus reviewer (REVIEW.md) found no lookahead in the signal path and eight smaller issues. All are fixed; rounds 1
and 2 are rerun in full with them (the earlier round 1-2 outputs are discarded; logs kept as r1_run2.log / r2_run1.log).
1. Targets now need a trade THROUGH by one tick (as limit entries do); a bar or market fill opening beyond the target
   exits at that open. Conservative: the NQ stack's design mean fell 0.166 → 0.133 in the reviewer's rerun.
2. Controls use the finalist's break-even management and, when the finalist has L7, the same 10% cost cap.
3. W_ny now follows PREREG rule 6 literally: only the sweep (E2/E3) or the limit fill (E1) must be in 08:30-11:00; the
   extra rule that the E2/E3 decision bar also be in the window is removed (it made the code 0.007R better on NQ).
4. An event whose confirmation is followed directly by a >30 minute gap is dropped (the leg dies at the break), and a
   market decision on the last bar before a break is not filled across it.
5. Fills at traded prices only: a limit whose bar opens beyond it fills at the open; see 1 for targets.
6. Crypto 15m tick = 1 bp of the close of the bar before each decision (was 1 bp of the split's median: future bars).
7. Drawdowns start their peak at the opening equity (stats.summary and the Monte Carlo).
8. Warm-up 60 days (was 7) so the L8 50-day mean exists from a split's first day; L1 SMT is judged against the round 1
   mean of the entry it runs on (E2/E3 when the pick is E1), not the pick's.
Engine reconciliation after the fixes: 98.9% of 3,901 shared trades within 0.01R in the engine's convention; the rest
are touch-only target fills, which the engine counts and this simulator no longer does (mine −0.078R vs −0.070R).

## D3 · Version budget overrun on BTC/ETH (found while writing the report, after all results)
PREREG capped a group at 16 versions. Round 1 (6) + round 2 (9 levers for crypto, the stack and the best single lever)
can reach 17, and did for BTC/ETH (17). NQ 16, forex 15, alts 16, memecoins 16; 80 in all as capped. BTC/ETH failed on
design whatever the count; no verdict depends on the extra version. Recorded, not hidden.
