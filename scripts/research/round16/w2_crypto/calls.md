# Part A: what the live crypto calls get wrong (round 16 W2, 2026-12-22)

Read-only autopsy of `data/portfolio/paper.json`: 282 closed crypto trades opened 2026-11-28 .. 2026-12-20, -5.33R,
17 trading days; 279 unfilled orders. Scripts: `a_load.py`, `a_calls.py`; every cut in `out/calls_tables.md`, the
trade table with the facts known at the call in `out/paper_trades_feat.csv`. BTC regime at each call = the round 14
label and the fast-bear flag on the UTC session before the call (as `src/edgewise/data/regime.py` reads it), from
Binance spot daily klines fetched to `data/btc_spot_1d.parquet`.

**Plain statement: the paper sample is small and entirely in-sample.** All 282 calls were made in ONE tape: fast bear
on every call (BTC 30-day return -22% to -44%), label bear (50) or mixed (232), never bull. Nothing below says
anything about a bull or a calm market. Day counts are the honest sample size, not trade counts.

## The rules (each: sample, days, whether history agrees)

1. **Never trade a watch-only row.** Rows of retired strategies (`watch_only: true`, D-192 shows them always) were
   traded 48 times: ICT Sweep CISD POI 47 (3 days, 44 of them on 2026-11-29 across 43 coins) and Trend Donchian 1,
   -18.16R, win 20.8%. That is the whole crypto loss and more (all crypto -5.33R). Opened as `how: matched` /
   `possible` (a press matched to a scan row), so these look like his own presses, not the bot (the bot keeps failed
   strategies out). History agrees strongly: ICT Sweep CISD POI v2-v5 validation -0.142R on 122,052 trades, all 18
   design cells negative (R15-12); Donchian F on all perps (A70, D-150). Edit: a watch row shows no entry / stop /
   target and no Paper button, only "retired: -0.14R a trade on 122k tests" (or the button asks once with that line).
2. **A call may miss confluences, never a gate or the trigger (the lead's rule) — consistent here, but untestable on
   this sample.** Class of each closed strategy call: fired, all met 4 trades (2 days) -0.20R a trade; fired, missing
   confluences only 43 (3 days) -0.37R; fired, missing a gate 1 (-1.02R); not fired, missing the trigger 3 (2 days)
   -1.10R; not fired, missing confluences only 3 (1 day) -1.02R. The 7 calls that missed a gate or the trigger or had
   not fired lost 7 of 7 (-7.36R, 4 days). On crypto the fired calls lose too (their rules are retired), so the paper
   cannot show that missing a gate is worse than missing a confluence. History test of near misses for one crypto
   rule: **not run**. The only crypto rules with near-miss calls are ICT and Donchian, which lose when they FIRE
   (R15-12, A70); a near-miss test on a losing rule cannot produce a usable rule. The live passing rules (Listing Decay
   Short, Delisting Notice Short, V36) are event rules with no partial state. Keep the rule as a scan principle.
3. **Keep intraday level-limit plans off on both sides (D-175 stays).** Paper: shorts +29.66R (89, 7 days), longs
   -8.19R (113, the same 7 days). The side split is market direction: in 100% of these trades the short side was WITH
   the BTC 7-day move and the long side against it, in the week BTC fell from -23% to -44% over 30 days. History
   disagrees with "shorts win": intraday shorts -0.057R a plan, longs -0.045R, losing in every year 2020-2026 (A72);
   no conditioned cell positive (A62). Do not restart the shorts on this paper result.
4. **Order block over fair value gap: do not use.** Intraday plans at an order block +0.27R (73, 7 days) vs fair
   value gap -0.03R (111, 7 days). Same 7 days; history (A62, 21 cells incl. level type) found no positive cell.
5. **Swing level-limit plans: keep as is.** 15 trades, 9 days, -2.42R (longs 4: -0.47R, shorts 11: -1.95R). No
   swing limit LONG opened after the fast-bear gate went in (D-190, 2026-12-13): the gate works as wired. History:
   swing limit longs in a fast bear -0.148R a fill (1,203), shorts +0.113R (2,116) (D-190); the paper's 11 shorts are
   too few to disagree.
6. **Do not extend the fast-bear gate to strategy swing longs by rule.** Paper: 5 strategy swing longs in the fast
   bear lost 5 of 5 (-4.72R, 4 days). History: for Donchian the gate removes under 3% of trades (R15-14, a no-op);
   Crash Rebound v2 earns its whole validation on crash days (R15-13), so the gate would delete its edge. Both are
   retired anyway; nothing to change.
7. **Do not cap calls per strategy per day for return; size them as one bet.** The 44 ICT calls of 2026-11-29 were
   one correlated bet (-13.5R in one day). Capping at the first k calls a strategy-day did not raise the mean (k=1
   -0.75R, k=3 -0.26R, all -0.36R a trade; 13 strategy-days). Evidence is for risk, not for return: treat same-day
   calls of one strategy as one risk unit (count days, not trades).
8. **Hour of day, hours since the scan, thin liquidity, stop distance in ATR, planned R:R: no rule.** Cells move
   between -0.17R and +0.31R on 25-70 trades over 5-7 days, with no monotone pattern; history (A14) finds no
   hour-of-day edge after costs. Planned R:R 2.0 strategy calls lost 7 of 7 (5 days) - too few to act on.
9. **Lead the crypto list with what has a measured edge.** The only crypto calls with a passed test are the
   forced-flow parts (Listing Decay Short, Delisting Notice Short, V36 condor). On paper since 2026-12-13: one
   Listing Decay Short (-1.02R). Everything else on the crypto list is a plan or a watch row without an edge; the
   Screener should say so on the row (a "measured" / "unmeasured" tag), so a press on an unmeasured row is a choice.

## Faults found
- 48 paper trades from watch-only rows (rule 1), including one Donchian press whose own `size_test` read "failed,
  -0.09R, 1,276 trades" at the time of the call (trade 278, 2026-12-18).
- 44 of the ICT trades point to the deleted `ict-sweep-cisd-poi.yaml` (known: round 15 W4 fault 5, handled in
  `brief.strategy_file()`).
- 11 crypto trades carry no `setup` at all (manual, -0.51R).
- Unfilled: 258 intraday orders unfilled against 202 filled (44% fill), in line with history (A72: 46%).
