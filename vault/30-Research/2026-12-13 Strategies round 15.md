---
type: research
market: [crypto, idx, us]
tags: [research, backtest, crypto, idx, us, round-15, low-timeframe, events, open-interest, monte-carlo]
source: claude
updated: 2026-12-13
---
# Strategies round 15: crypto low-timeframe rules, every existing strategy, a forced-flow book (2026-12-13)

Rassam, 2026-12-13: "create multiple strategies, multiple entries for crypto trading in low time frame. This is minutes
to hours max ... do multiple rounds of testing and back testing and everything else, Monte Carlo simulations ... I also
want to improve all of the existing strategies, and I want you to make your own strategy from the knowledge gained".
Decisions: D-195 (what changed), D-196 (the calls taken while Rassam slept). Numbers: [[2026-12-13 Round 15 backtests]].

## Verdict
- **No new crypto low-timeframe rule passes.** 154 versions over five workstreams, 130 of them on crypto (W1 30, W2 34,
  W3 30, W4 36; W5 24 on IDX and US), each with a prereg, a design split (before 2023), one validation read per finalist (2023-26, by year), two
  controls, a 5,000-draw Monte Carlo and the demo account at 1x and 2x costs.
- **Why, in one line:** several new signals beat random entries, but each one's gross edge was smaller than the round
  trip cost. BTC/ETH open-interest breakout +0.091R gross against 0.098R costs (W1); alts lagging a BTC impulse +0.15%
  to +0.26% gross against 0.30% (W2); the ICT Sweep trigger +0.07R over random against 0.12-0.15R costs on 122,052
  trades (W4). Ledger cause F4 again.
- **What changed in the app:** the delisting short now enters at its tested time and outside the picker (it gave away
  about 40% of its measured edge by entering at the bot's next check); a notice for one contract no longer shorts a
  different contract with the same coin name; the Screener's watch-only notes show round 15's numbers.
- **Claude's own strategy:** [[Crypto Forced-Flow Book]], the three crypto rules that pass run together under the 5%
  open-risk limit: +45.4% over 2024-07 to 2026-10 at 1x costs (max drawdown -8.7%, Monte Carlo 5th percentile +7.3%),
  +26.2% at 2x. All three parts already run, so it needs no new switch.

## The workstreams
| | What | Versions | Result |
|---|---|---|---|
| W1 (Opus) | BTC/ETH 1m bars + 5-minute open interest + taker flow: OI flush rebound, taker absorption, OI-confirmed range break, covering-break fade, volatility gate | 30 | none passes; F3c breakout passes design (+0.225R, 204 trades) and fails validation (-0.007R, 328) |
| W2 (Opus) | 555 point-in-time alt perps: BTC-impulse lead-lag, coin volume shock with taker flow, hourly beta-hedged dispersion | 34 | none passes; V33 validation +0.161R but one day (2025-03-02) carries it |
| W3 (Opus) | Announcement trades at minute resolution; the delisting short's entry latency | 30 | no new family; bot timing fixed |
| W4 (Sonnet) | Every existing crypto strategy: regime, fast-bear, hour and volatility gates, entries, exits | 36 | none passes; ICT Sweep -0.142R validation; Crash Rebound v2 +0.405R but 10 crash days carry it |
| W5 (Sonnet) | IDX hourly v3, IDX dailies, NASDAQ rules | 24 | no profitable change; findings below |
| Lead | The forced-flow book | 1 | +45.4% capped, 1x |

## What was learned (new to the vault)
- **Entry latency on the delisting short** (validation 142 trades, 55 days, R at 1x): 1 minute after the notice +1.37,
  2 min +1.09, 5 min +0.60, 15 min +0.67, 30 min +0.95, 60 min +0.82, the tested hourly entry +0.86, the bot's next
  check +0.50. The 1-minute entry failed its design check (14 trades, one event decides it), so it is not wired.
- **Round 10's "+3.15R one bar earlier" was a lookahead leak**: it entered at the open of the hour that holds the
  notice, before the notice was public (`crypto_round10/event_shorts/design.py:109`). Corrected in the strategy note
  and the ledger.
- **5-minute open interest is read at its stamp:** it correlates 0.20 (BTC) / 0.46 (ETH) with the same 5 minutes' price
  move against 0.10 / 0.20 with the next, so research must read each row one period after its stamp.
- **IDX hourly rules on corrected detectors** (W5): rounds 13, 14 and 14.5 scored four hourly rules with trade files
  written before the D-186 detector fixes. Fresh runs: Gap-Down on the app window +0.074R (56 trades) becomes -0.112R
  (105); Prior-Day High Break -0.248R becomes +0.081R; on the never-tuned 2020-23 window all four still lose. No regime
  gate makes the eight hourly rules profitable; Sweep Reclaim in the mixed label was the only cell that survived its own
  test, on two rebounds.
- **Gap Drift's longer hold is basket drift:** 40 bars instead of 20 lifts validation from +0.54R to +0.87R, but random
  entries in the same stocks gain +0.19R from the same change; today's Nasdaq-100 list makes every longer hold look good.
- **The open-risk cap halves the crypto book:** uncapped +105.2% with open risk up to 20.5%; capped at 5% +45.4%.

## Faults found
1. The bot entered the delisting short at its next check, up to an hour late, and through the picker. Fixed (D-195).
2. `binance_notices` mapped BOBUSDT and 1000000BOBUSDT to one coin. Fixed (D-195).
3. Round 10's lookahead leak in the "+3.15R" figure. Corrected.
4. The IDX bot's near-miss route buys stocks that miss only the bull-regime gate. D-193 chose this knowingly; kept (D-196).
5. `regime("idx")` reads NaN on the first session after a closure of more than 5 days (about 2 a year), so a gated
   hourly rule skips it. Left as is: the safe failure (D-196).
6. Research harness faults, research only: round 10 `lib.funding_r` gave zero funding before a coin's first funding
   stamp; round 10 `lib.demo` ordered same-time entries by coin; round 14's `prime_regime` no longer runs on today's
   `regime.py`; W1 and W2 each found and fixed bugs in their own harness before any result was used.
7. Data: the shared 15m set covers only 57% of design and 37% of validation member months (survivor-leaning; W2 fetched
   499 more coins); the ETH open-interest archive starts 2021-12-01; OI faults BTC 2021-05-22 and ETH 2026-10-15
   (masked); flat no-trade bars are 24-71% of delisting-coin minutes in 2022-23.

## Not tested
Liquidation history (not free for USDT perps); second-level order flow (effects last seconds against a 0.14% round
trip); Bybit and OKX listings (no design-era history in their APIs); a survivor-free US universe; a held-out hourly IDX
window; the live bots themselves (no Play in research).

Reports: `scripts/research/round15/` (BRIEF, w1-w5 reports and changes, `lead_book/`). Ledger: round 15 rows R15-1 to
R15-16 in [[Crypto research ledger]]. Related: [[2026-12-13 Strategies rounds 14 and 14.5]], [[Dev Board]].
