---
type: research
date: 2026-12-10
markets: [crypto, idx]
status: done
tags: [research, forward-test, exits, early-exit, limit-plans, paper]
source: claude
updated: 2026-12-10
---

# Forward bot early exits (2026-12-10)

Asked: Rassam, 2026-12-10: "make forward bot be able to close early without having to hit SL".

**Verdict.** The bots can now close a paper trade before its stop, but no rule has earned the right to. Of 20 rules on
218,719 history fills of the bot's limit plans and 6 on 235 IDX strategy trades, one passed design (a 3-day stale
exit on swing plans) and it failed its holdout. The switch is built and on by default; until a rule passes, nothing
closes early. Tables: [[2026-12-10 Forward bot early exits backtest]]. Method: `scripts/research/early_exits/PREREG.md`.

## What the paper trades show
264 closed crypto trades, 2026-11-28 to 2026-12-09 (`live_replay.py paths`, from a copy of the ledger):
- 177 hit the stop. 101 of them (57%) were +0.5R or better first, 56 (32%) +1R or better.
- The 56 that reached +1R still averaged -0.46R (39% above 0): the bot's protect exits (a third off and break-even at
  +1R, D-135) already keep part of it. The 45 that reached +0.5R to +1R averaged -1.08R.
- 28 of the 86 target hits went to -0.5R or worse first. A tighter exit would have closed those as losses.
So "it was in profit before the stop" is common, and it is also common on the trades that end at the target.

## What was tested
Each rule is decided on a close of the setup's own bar (1h intraday, 1d swing) and closes at the next bar's open; the
stop and target stay and are never moved. Thesis broken (a close past the level's far edge or its middle), stale (no
gain after N bars), give-back (a gain given back), regime flip (BTC or IHSG crosses its 50-bar EMA against the trade),
momentum fade (closes in a row against the trade after a gain), funding drag. "Opposite setup" was not tested: the
history plans do not keep the scan's score that picks a coin's side.
- Crypto: D-157's stored plans of the bot's level limits (point-in-time top 250), walked with round 10's code. The
  baseline equals round 10's protect result on every fill. Design 2020-01 to 2024-06, holdout 2024-07 to 2026-11.
- IDX: the out-of-sample trades of 52w v10 and Alt v4, the two IDX strategies the IDX bot trades, on daily bars.
- This is round 2 of 5 for "close a bot trade before its stop" (round 10's B1 to B4 were round 1).

## Results
- Intraday plans: every rule loses or does nothing. The thesis exit costs -0.0065R a fill (CI -0.0088 to -0.0041),
  the give-back exit -0.0050R (CI -0.0074 to -0.0024): the trades they close end better, on average, when left to
  their stop, target and protect exits.
- Swing plans: the 3-day stale exit (under 0R at the third daily close) passed design: +0.010R a fill at 1x and 2x
  costs, CI +0.002 to +0.018, 4 of 5 years, drawdown 343R to 218R. On the 2024-07 to 2026-11 holdout it kept +0.0024R,
  with a CI from -0.011 to +0.016 and shorts at -0.013R. Not adopted.
- IDX 52w trades: none passes. Selling when IHSG falls under its 50-day EMA costs -0.43R a trade, the 3-close fade
  -0.28R: the trades they close end better, on average, on the strategy's own trail and 100-day average exits.
- The paper ledger (one look): on the bot's 190 intraday limit trades the give-back exit would have added +0.083R a
  trade (CI -0.028 to +0.185) and the thesis exit +0.032R. Twelve December days in one market do not overturn
  198,106 history fills where both lost with their CI under 0; and the bot's intraday plans are off since D-175.

## What changed in the app
- `src/edgewise/forwardtest/early.py`: the rules (one `Tracker`, the same code in the research walk and the bot).
  The broker decides them on closed bars only, waits for a bar it cannot read rather than skip it, never acts on bars
  walked before the rules were on (as D-137 for protect), and closes with reason "early" and a `detail`, such as
  "thesis broken: 1h close 0.1834 above zone top 0.182".
- `config/screener.yaml` `forward_bot.early`: the rules that run, by market and trade group. Empty: nothing passed.
- Each bot's settings: `early` (on by default) and `early_rules` (one switch per listed rule), in the status payload,
  the API and the Forward bot panel. Loss reviews and the Paper panel show "Early exit" and the rule.

## Not tested
Opposite setup; IDX breadth (IHSG's EMA stood in); crypto strategy trades (Listing Decay Short, Delisting Notice Short:
round 10 found a thesis exit on the listing short worse by 0.061R, and the layer stays off on them); the IDX test years;
closing part of a trade. Live funding is the broker's flat rate; the history test used real funding.

## Next
A rule goes into `forward_bot.early` only after it passes the pre-registered chain. The swing holdout (2024-07 to
2026-11) is now read once for B1; a later round needs new data or the forward test's own trades. Three rounds are left.

## Decision after the test (2026-12-10, lead, D-182)
No rule passed, so the layer alone would never close a trade early, which is what Rassam asked for. B1 (a crypto swing
plan still under 0R at its 3rd daily close is closed at the next open) now runs on paper as a forward test with its gate
**not passed**, the way D-173 put the delisting short on paper: it raised total R and cut drawdown in both the design
years (+716.4R to +927.2R, drawdown 342.8R to 217.6R) and the holdout (+415.6R to +449.8R, 286.9R to 255.1R), at a lower
win rate (holdout 51.7% to 46.4%, break-even 44.7%). Its live trades are its record. Every other rule stays off, IDX runs
none. Undo: delete the `"limit:swing"` line under `forward_bot.early.crypto` in `config/screener.yaml`.
