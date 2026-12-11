# Forward bot early exits: pre-registration (2026-12-10, written before any test read)

Asked: Rassam, 2026-12-10: "make forward bot be able to close early without having to hit SL".
Family: "close a bot trade before its stop". Round 10 (D-174) was round 1 on the intraday limit plans (B1 to B4, each
instead of the bot's protect exits, all failed). This is round 2 of 5.

## What is already known (read before this file)
- The ledger's 264 closed crypto paper trades: reasons (stop 177, target 86, manual 1) and R by setup (lead's count).
  Their per-rule outcomes are not known.
- D-157 read 2024-07 to 2026-11 for the plain limit plans; round 10 read it for B1 to B4 without protect. No early rule
  on top of protect has been run on any period.
- The IDX trades used below are the out-of-sample trades of batch jobs 00d4c3698ecf (52w v10) and c8c83c5493ce
  (52w Alt v4), already read for those strategies' grades. Only their year counts were read for this file.

## Rules (each decided on a close of the setup's own bar, acting at the next bar's open; the hard stop stays)
Shared code: `src/edgewise/forwardtest/early.py` (`Tracker`), the same in the research walk and the live bot.
"Bars after the fill": the fill bar is bar 0; its close counts for A, C, E, F, G; its high or low counts toward the
best price only for a market fill (as `broker._in_trade`).
- A1 thesis: a close beyond the level's far edge (long: under the zone bottom; short: above the zone top). Limit plans only.
- A2 thesis, tighter: a close beyond the zone's middle. Limit plans only.
- B1 stale: at the close of bar N after the fill, under 0R. Intraday N = 6 (1h); swing N = 3 (1d).
- B2 stale: at the close of bar N, under +0.25R. Intraday N = 12; swing N = 5.
- C1 give-back: best close-to-date reached +0.5R (from closed bars' highs/lows), then a close at or under 0R.
- C2 give-back: best reached +1R, then a close at or under +0.25R.
- E1 regime flip (crypto): BTC (Binance spot BTCUSDT, same bar size) closes on the wrong side of its 50-bar EMA,
  having been on the right side at the fill bar's close.
- F1 momentum fade: best reached +1R, then 2 closes in a row against the side.
- F2 momentum fade: best reached +0.5R, then 3 closes in a row against the side.
- G1 funding drag (perps): funding paid so far is at least 0.1R and the close is under 0R.
- D (opposite setup): NOT tested. The live bot picks a coin's side by the scan's score, which the stored history plans
  do not keep. Stays off.

## Crypto limit plans (the bot's level-limit plans, D-157's stored history plans, round 10's walk)
Baseline: the bot's exits today: stop, target, forward_bot.protect (config/screener.yaml). The walk with no rule must
equal round 10's `prot_r1` on every fill (self-check, reported).
Design: plans made 2020-01-01 to 2024-06-30 (lib.CUT). Unit: one fill, 1R each. Costs 1x and 2x (lib.scaled).
Versions: A1 A2 B1 B2 C1 C2 E1 F1 F2 G1 for intraday and for swing = 20, plus at most one COMBO per kind = 22.
Design pass, per kind, both sides pooled:
- P1 dR a fill (rule minus baseline) at least +0.010 at 1x and above 0 at 2x.
- P2 95% bootstrap CI of dR a fill above 0 (resampling fill days, 2,000 draws, seed 7).
- P3 dR above 0 in at least 4 of the 5 design years (2020, 2021, 2022, 2023, 2024-H1).
- P4 neither side below -0.005 dR at 1x.
- P5 max drawdown of cumulative R (fills in exit order) no more than 5% worse than the baseline's.
COMBO: every single rule of the kind that passes P1 to P5, together (the first to fire closes). The candidate for the
holdout is the COMBO if it passes P1 to P5 and beats the best single rule's dR, else the best single rule. One candidate
per kind at most; none when nothing passes.
Holdout: plans made 2024-07-01 to the end of the store. One look, candidate only:
- H1 dR above 0 at 1x and 2x. H2 day-clustered bootstrap 95% CI lower bound above 0. H3 neither side below -0.005.

## IDX strategy trades (the IDX bot trades strategies only)
Trades: the saved out-of-sample trades of jobs 00d4c3698ecf and c8c83c5493ce, on daily bars (load_ohlcv, Yahoo).
Their own exits stay; a rule acts only when it closes the trade before its own exit. Costs: broker.costs (fees, slip),
IDX tick, priced at the next session's open. dR is recomputed both ways with one formula (baseline must match the
stored R within 0.02R on 95% of trades, else the IDX part is reported as not measurable).
Design: entries 2021 to 2024 (121 + 114 trades). Test: entries 2025 to 2026 (196 + 143), one look, candidate only.
Versions: B3 stale (10 sessions, under 0R), B4 stale (20 sessions, under +0.5R), C3 give-back (+2R then a close at or
under +0.5R), C4 give-back (+1R then at or under 0R), E2 regime flip (IHSG, IDX:COMPOSITE, closes under its 50-day EMA
having been above it at entry), F3 fade (+1R then 3 down closes) = 6, plus a COMBO as above.
Pass: P1, P2 (resampling entry days), P4 (long only, so P4 is P1), P5, and P3 as at least 3 of the 4 design years.
Test: H1 and H2. A, C1, C2, F1, F2 and G do not apply (no zone, no perps; IDX swing trades run for weeks).

## Live check (one look, after the holdout)
The 264 closed crypto paper trades and the open ones, replayed on Binance and Bybit 1h klines (load_ohlcv): MFE and MAE
paths, stop-outs that were +0.5R and +1R first, and each candidate's effect. A candidate that passed the holdout is
switched on for its kind only if it also raises avg R and total R on the bot's live trades of that kind (n is small:
a guard against a live break, not proof). Every rule's live effect is reported, passed or not. Bootstrap CI on dR.

## Reported for every version
Fills, fills a year, win rate, break-even win rate (avg loss / (avg win + avg loss)), avg R, total R, max drawdown in
R, dR with CI, by kind and side, and how often the rule fired.
