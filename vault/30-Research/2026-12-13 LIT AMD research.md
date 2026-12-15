---
type: research
date: 2026-12-13
market: [us, forex, crypto]
status: done
tags: [research, intraday, ict, lit, amd, inducement, nq, forex, crypto, prereg]
source: claude
updated: 2026-12-13
---
# LIT AMD research (2026-12-13)

**Asked (Rassam, 2026-12-13):**
- Understand the LIT AMD strategy in restnnn's TikTok video, implement it and improve its confluences.
- Backtest it on NQ, crypto and forex.
- Tune it for crypto majors, alts and memecoins.
- Subagents were allowed. Rassam went to sleep after asking, so every open choice took the recommended option (D-197).

**Answer:**
- Nothing passes.
- The literal rule has no edge before costs in any market and loses after costs everywhere: 30 of 30 versions fail on
  design data.
- The tuning found one NQ version (the "stack") that made **+0.164R on 2023-2026 validation, positive in all four
  years, beating random and shifted entries**. It fails the D-188 paper-route rule on two of 13 items: it is not
  robust without its 10 best days, and its design bootstrap 5th percentile is below zero. It was left off paper while
  Rassam slept; on his word it runs on paper since 2026-12-13 as an unpassed test (D-198, see Open).
- Forex, BTC/ETH, alts and memecoins fail on design, mostly because 1m/5m stops are smaller than costs can carry.

Rule: [[LIT AMD Inducement]]. Every number: [[2026-12-13 LIT AMD Inducement NQ FX crypto 1m]]. Concept:
[[Inducement]] (measured section added).

## The video
"HOW I CAUGHT THESE HIGH RR TRADES ON CPI USING LIT (FREE BREAKDOWN)", restnnn, uploaded 2026-12-10, 15:37 long.
- Read through a local WhisperX transcript (small model) and 14 scene frames.
- It covers NQ1! 5m/1m, plus ES, gold and crude, on the FOMC (9 Dec) and CPI (10 Dec 2026) days.
- The video itself is a trader's own breakdown of two days, not a tested record.

What it teaches:
- **Inducement:** "a high in the middle of the range" of a distribution leg. Its re-sweep is the trade, in the leg's
  direction.
- **The stop** goes above the protected high, "no matter what".
- **The target** is the draw on liquidity.
- **Entries:** a limit on the sweep, an F-BOS (structure break after the sweep), or exhaustion candles.
- **Levels:** the daily open, 1m/15m order blocks, hourly FVG, MSNR levels.
- **SMT with ES:** "divs hold accumulation".
- **News:** CPI and news days are named as the big opportunities.

## How it was codified and tested
- **Codification:**
  - Leg = a structure break with 1.5 ATR displacement.
  - Inducement = a swing high 25-75% up the leg range.
  - Three entries (limit, F-BOS, exhaustion) × two windows (any hour, NY AM 08:30-11:00).
  - Target = leg low; stop = protected high / sweep high / candle high; 8-hour time exit.
  - Full rules in `scripts/research/lit_amd/PREREG.md`, hashed before any result.
- **Rounds:**
  - Round 1: the literal rule.
  - Round 2: nine levers one at a time on design data: SMT, POI, news days, the other window, R:R ≥ 2, break-even,
    costs ≤10% of risk, trend, slower structure for crypto. Then the stack of every lever that helped.
  - Round 3: one validation read per finalist, with random and shifted controls, a Monte Carlo and a demo account.
- **Checks:**
  - Simulator self-tests and a reconciliation against the official engine: 98.9% within 0.01R.
  - Truncation causality test: same signal on bars cut at the decision.
  - An independent Opus code review (`REVIEW.md`). It found no lookahead and eight smaller issues. All were fixed
    and rounds 1-2 rerun before the validation read (DEVIATIONS D2).
- **Data new to the project** (git-ignored, under `data/cache/lit_amd/raw/`), from LSE Data's free key:
  - NQ and ES front-month futures 1m, 2017 to 2026-12-11.
  - EURUSD, GBPUSD, USDJPY and AUDUSD 1m for the same years.
  - The free plan gives 10 years and 12.5M rows a day; the fetch used most of one day's quota.

## What was learned
1. **A mid-range sweep is not a signal on its own.** Before costs, the literal trade averages about 0R or less in
   every market: NQ −0.11 to −0.02R, forex −0.09 to +0.09R, BTC/ETH −0.02 to +0.07R, alts −0.08 to +0.01R. This
   matches [[Power of Three]]: on BTC the AMD shape is no more common than chance.
2. **Costs decide 1m trading.** Median round-trip cost per trade, in R:
   | Market | Median cost per trade |
   |---|---|
   | NQ | 0.07-0.24R |
   | Forex | 0.29-1.52R |
   | BTC/ETH | 0.29-1.35R |
   | Memecoins | 0.73-3.23R |
   The best single NQ lever was costs ≤10% of risk, which keeps only the wider stops.
3. **The video's own confluences did not help on NQ.**
   - SMT with ES lowered the mean (−0.205R vs −0.173R).
   - CPI/NFP/FOMC days were the worst validation days: 8 trades, −0.60R each.
   - What helped: a POI between the inducement and the protected high, break-even at +1R, and the cost cap.
4. **The NQ stack's validation profit is a handful of wins.** Each of the 10 best days is a single +1.4R to +3.0R
   trade. Without them, −0.147R. About 20 trades a year at a 43% win rate is too few to separate skill from luck in
   four years (t = 1.14).

## Choices made while Rassam slept (D-197; each can be undone)
- **Read the transcript locally** (WhisperX), not through the configured cloud backend: a cloud backend would upload
  his audio.
- **Kept the house costs:** 100 bps a side for memecoins and 1 bp for forex (`markets.yaml` placeholders), with no
  softer costs.
- **Did not put the NQ stack on paper.** It failed the preregistered rule, and the paper bot has no NQ account, live
  NQ feed or inducement DSL function. Rassam can still send it to paper as an unpassed test (the D-173 route); that
  needs those three pieces built first.
- **Wrote no strategy YAML**, because no version passed. The research harness stays in `scripts/research/lit_amd/`
  for reuse.

## Open
- **NQ stack on paper as an unpassed test** (Rassam's call). Expected: about 20 trades a year, so 30 trades takes
  about 1.5 years.
  - **Done 2026-12-13 (D-198):** `src/edgewise/forwardtest/lit_nq.py` judges each New York session the evening after
    on LSE Data 1m, the backtest's own source, with the research rule copied unchanged.
  - Not built: the three pieces named above. Yahoo NQ=F, the only free live feed, matched LSE to the tick on 36% of
    bars. A scan every 30-60 minutes would enter a 12-minute trade late.
  - A day-by-day replay of 2017-26 gives round 3's 74 + 75 trades exactly. Record: `data/portfolio/forward-bot/lit_nq.json`.
- **The new NQ/ES/forex 1m data** opens intraday research outside crypto. No other NQ or forex intraday rule has been
  tested in this project yet.
