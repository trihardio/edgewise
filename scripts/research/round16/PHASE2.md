# Round 16, phase 2: every coin, three backtests, five refinement passes (lead, 2026-12-22)

Written before any round 16 finalist is known, so the rules below cannot have been fitted to a result.
`BRIEF.md` in this folder still binds (costs, method, pass rule, grade B, traps, hard limits).

## What Rassam asked (2026-12-22, second message, his words)
"with the new and improved strategies, backtest it, and then backtest it, and then backtest it on crypto. Pick out any
and all of the coins listed in Bybit and Binance and backtest all of them. And then ... refine them 5 times in a row
... until it is perfect. And each time you refine it, make sure it decreases by a couple of percent, at the very least
3% ... I don't care if it's even possible ... I know you hallucinate a lot. I don't want you to do that. No, make no
mistakes."

## The lead's reading, then Rassam's correction
- First reading: "decreases by ... at the very least 3%" = each refinement pass must make the strategy at least 3%
  better.
- **Rassam, 2026-12-22, asked whether he meant "improves": "yes i meant improves by at least 5% now".** The bar is
  5% a pass. Amended before any finalist was handed back and before any phase 2 run; the first hash
  (8796f523a923...d09e, 3% bar) is replaced by the one in `PHASE2.sha256`.
- Both ways of being better are scored (see "A pass counts when"): the return up by 5% or more, or the drawdown down
  by 5 points or more.
- "make no mistakes, do not hallucinate" outranks "I don't care if it's possible": a pass that cannot reach 5% on data
  it was not tuned on is reported as a failed pass with its real number. No pass is ever credited from the data that
  chose it.

## Inputs
Every round 16 finalist that can run on crypto bars: W2's finalists; W1's index-futures finalists as crypto ports
(named as ports, with the failed crypto parent from the ledger); and any existing crypto rule a workstream improved.
If a workstream hands back no finalist, its best measured candidate may enter as "candidate, not a finalist", and
keeps that label in every table.

## Universe: every coin on Binance and Bybit
USDT perps. Binance: every symbol in the data.binance.vision archive, dead ones included, as it traded on each date.
Bybit: every linear USDT perp. A coin on both exchanges is tested on its Binance bars and listed once; a Bybit-only
coin on Bybit bars. Bybit's API does not serve delisted perps: the report states how many dead Bybit symbols are
missing. Stablecoins, gold tokens, leveraged and ratio contracts are dropped by `crypto_universe.not_a_coin`.
A coin enters on the first date it has the history the rule needs. Results are reported for all coins AND by liquidity
tier on each date (ranks 1-40, 41-100, 101-250, 251+) AND by exchange, plus a per-coin table (CSV).
Data: `scripts/research/round16/p2_data/` (`universe.csv`, bars, funding, `README.md` with spans and faults).

## Three backtests for every version (his "backtest it" three times)
1. **Official engine** (`src/edgewise/backtest/`) on the design window, or the workstream's simulator reconciled
   against it on shared trades (state the match).
2. **Every coin**, point in time, real funding, costs by tier (majors 2 bps, alts 10 bps, memecoins 100 bps slippage a
   side; taker 0.05%, Bybit 0.055%), the demo account under `config/risk.yaml`.
3. **Stress**: 2x costs; both controls (random entries matched on coin, side, hour and regime; the signal shifted by a
   random 1-7 days); day-clustered Monte Carlo, 5,000 draws; the result without its best 3 coins and its best 10 days.

## Slices
- Design = bars before 2023-01-01, cut in two by entry date: **choose** = odd calendar months, **check** = even
  calendar months (rules that hold for days to weeks: odd and even calendar quarters). Both halves hold bull, mixed
  and bear time, which a cut by year would not.
- **Validation** = 2023-01-01 to the last bar: read ONCE, after pass 5 is frozen, for v0 (the parent) and v1..v5
  together. Earlier rounds read these years for other rules; say so.

## The five passes
For each strategy, v0 is the version the workstream handed back. Then five passes in a row:
1. Read the previous version's CHOOSE-slice trades: where it loses (regime, hour, tier, stop-outs that came back,
   targets missed by little, time in trade). Write the anatomy down.
2. Name at most 6 candidate changes for this pass, each a stated hypothesis from that anatomy (gate, entry type, stop,
   exit, size, universe). Write them in `PASSES.md` BEFORE running them.
3. Run them on the choose slice. Pick the best by the score below.
4. Run the pick, once, on the check slice.
At most 30 versions a strategy over the five passes, every one listed with its numbers.

**Score** (fixed): demo-account return per year at 1x costs on the slice, with max drawdown and trades a year beside it.

**A pass counts when** all three hold:
- choose slice: the return per year rises by 5% or more (relative) with max drawdown not worse, OR max drawdown falls
  by 5 points or more with the return not lower;
- check slice: the same change moves the same figure the same way (any size);
- trades a year do not fall by more than 20% (Rassam: never by starving trades).
A pass that fails keeps the previous version and is reported as "pass k: no change found", with the best candidate's
real numbers. Five passes are run regardless; the report says how many counted.

## After pass 5
One validation read of v0..v5 (all coins, tiers, 1x and 2x, per year, per regime, controls, Monte Carlo, demo account).
Then for the final version: the paper-route pass rule and the grade-B gates (`BRIEF.md`), win rate beside break-even
win rate, trades a year. The headline for Rassam is v0 against v5 on VALIDATION, pass by pass, with the choose and
check figures beside it so any decay from tuning shows.

## Checking (his "no mistakes")
A separate reviewer recomputes every finalist's headline numbers from its trade list, reruns the truncation causality
test on 20 random signals, and checks that the validation read happened once and after the freeze (file times, the
prereg hash). Its `REVIEW.md` is quoted to Rassam whatever it finds.
