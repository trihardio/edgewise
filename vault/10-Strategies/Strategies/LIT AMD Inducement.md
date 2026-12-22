---
type: strategy
status: backtesting
market: [us, forex, crypto]
symbols: [CME:NQ1!, FX:EURUSD, FX:GBPUSD, FX:USDJPY, FX:AUDUSD, BINANCE:BTCUSDT.P, BINANCE:ETHUSDT.P]
timeframe: 1m
yaml: none (research harness scripts/research/lit_amd/; the NQ stack runs on paper from src/edgewise/forwardtest/lit_nq.py, see Wiring)
tags: [strategy, intraday, ict, smc, lit, amd, inducement, nq, forex, crypto]
source: claude
updated: 2026-12-13
---
# LIT AMD Inducement

From restnnn's TikTok breakdown "How I caught these high RR trades on CPI using LIT" (2026-12-10, 15:37; NQ, ES, gold,
crude on 5m and 1m charts). Codified and tested on 2026-12-13 for Rassam: [[2026-12-13 LIT AMD research]], report
[[2026-12-13 LIT AMD Inducement NQ FX crypto 1m]], decision D-197.

**Verdict:** no version passes. All 30 literal versions (5 markets x 3 entries x 2 windows) lose on design data. The one
finalist, the NQ stack below, made +0.164R on 2023-2026 validation with every year positive, but it fails the
paper-route rule on two of 13 items: design bootstrap 5th percentile −0.133R, and −0.147R without its 10 best days.
Status stays `backtesting`. Since 2026-12-13 (D-198, Rassam: "put LIT NQ on paper") the NQ stack runs on paper as an
unpassed forward test, as the delisting short does. The forex, BTC/ETH, alts and memecoin versions are rejected.

## Hypothesis (the video's)
After a distribution leg (an impulse that breaks structure), price re-accumulates and leaves "a high in the middle of
the range". Price returns to sweep that inducement while the leg's origin (the protected high) holds, then continues
to the draw on liquidity (the leg's low). SMT with ES, the daily open, order blocks, fair value gaps and CPI days add
confluence ([[Inducement]], [[Power of Three]], [[Liquidity Sweep]], [[Order Block]]).

## Rules as codified (short; long is the mirror)
- Structure bars S = 5m (crypto alts and memes 1h), entry bars E = 1m (15m). Swing pivots 2 bars each side, known
  2 bars later.
- Leg: an S close below the last confirmed swing low. Protected high H = the highest high since that swing low.
  Displacement H − close ≥ 1.5 ATR(14). The leg is live for 48 S bars, until H trades, or until a break in the bars.
- Inducement I: a swing high confirmed after the break, below H, sitting 25-75% up the leg range [LL, H].
- Entries: E1 = sell limit at I. E2 (F-BOS) = after a 1m sweep of I, the first 1m close below the sweep bar's low,
  within 30 bars. E3 = a 1m exhaustion candle that sweeps I and closes back below it.
- Stops: E1 above H; E2 above the sweep high; E3 above the candle. Buffer = 0.05 ATR.
- Target: LL. Skip if the planned reward:risk is below 1. Time exit after 8 hours; never held across the 17:00 New
  York break.
- **NQ finalist (the "stack"):** E2, sweep between 08:30 and 11:00 New York time, plus:
  - POI: an unfilled leg FVG or the 18:00 session open lies between I and H, and the sweep reaches it.
  - Break-even at +1R.
  - Costs (1 tick + $2.25 a side) at most 10% of the planned risk.

## Results (design 2017-22 / validation 2023-26 for NQ and forex; crypto 2020-22 / 2023-26)
| Version | Design: trades, mean R, PF [2x] | Validation | Verdict |
|---|---|---|---|
| NQ stack | 74, +0.111, 1.22 [+0.067] | 75, +0.164, 1.35 [+0.130]; years +0.16 / +0.19 / +0.18 / +0.12 | fails 2 of 13 paper-route items |
| NQ best literal (E2, NY AM) | 568, −0.173, 0.76 | not read | fails on design |
| Forex best (E1 NY AM + costs ≤10%) | 180, −0.165, 0.71 | not read | fails on design |
| BTC/ETH best (E1 NY AM, POI + 15m structure) | 280, −0.333, 0.56 | not read | fails on design |
| Alts best (E1, 4h structure, costs ≤10%) | 8,034, −0.079, 0.70 | not read | fails on design |
| Memecoins best (E1 NY AM) | 129, −0.820, 0.11 | not read | fails on design |

The full grid is in [[2026-12-13 LIT AMD Inducement NQ FX crypto 1m]].

## What the tests say about the video's claims
- **Inducement sweeps:** before costs the literal trade makes about 0R in every market (NQ −0.11 to −0.02R). The sweep
  alone does not predict the leg's continuation.
- **SMT with ES:** made NQ worse (−0.205R vs −0.173R).
- **CPI, NFP and FOMC days:**
  - Too few to judge in design: 59 trades, −0.038R.
  - The worst days in the NQ validation: 8 trades averaging −0.60R, against +0.26R on other days.
- **What helped on NQ:**
  - Keeping only trades whose stop is wide enough that costs stay under 10% of it.
  - Requiring a POI between the inducement and the protected high.
- **Crypto and forex:** 1m/5m stops are a few basis points wide. Round-trip costs, as a median per trade:
  - forex 0.29-1.52R and BTC/ETH 0.29-1.35R (1m entries);
  - alts 0.10-0.41R (15m entries);
  - memecoins 0.73-3.23R, at the house 100 bps a side, so no intraday memecoin version can pay;
  - NQ 0.07-0.24R.

## Wiring
**The NQ stack on paper (D-198, since 2026-12-13, first session Monday 2026-12-14).**

D-197 had said this would need three things: an `inducement_*` DSL function, a live NQ 1m feed and an NQ account.
It was built the V36 way instead (D-190): `src/edgewise/forwardtest/lit_nq.py` carries the research rule unchanged.
- **Data:** each New York session is judged once, from 00:30 UTC the next day, on LSE Data `futures/NASDAQ100` 1m,
  the backtest's own source. Yahoo NQ=F matched LSE to the tick on only 36% of bars. LSE stores a day only after it
  ends, so trades appear the evening after, never live. LSE keeps ten years, so a missed day is read later.
- **Size and limits:** every signal at `config/risk.yaml → paper_route` (0.25% of the commodity paper account). It
  stops at −5R total or after 30 trades averaging below 0R. Promotion is flagged at 30+ trades averaging +0.15R or
  better, never automatic.
- **Where it lives:** ledger `data/portfolio/forward-bot/lit_nq.json`; API `GET /api/forward-bot` → `lit_nq`; no UI
  panel. It runs from the bot loop while the crypto bot plays and the Mac is fully awake (D-217).
- **Proof it is the tested rule:** replayed day by day on 2017-2026 it gives round 3's 74 design and 75 validation
  trades exactly. `tests/test_lit_nq.py` (37 tests) ties each stage to the research code.
- **Not in** the DSL, the Screener or the picker. A scan every 30-60 minutes would enter a 12-minute trade late.
