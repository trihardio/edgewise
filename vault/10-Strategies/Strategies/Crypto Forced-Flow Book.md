---
type: strategy
status: forward-testing
market: crypto
timeframe: mixed (1h entries, holds of hours to weeks)
tags: [strategy, crypto, book, event, short, options, own-strategy]
source: claude
updated: 2026-12-13
---
# Crypto Forced-Flow Book

Claude's own strategy from round 15 (2026-12-13, D-195), built from what fifteen rounds of crypto tests measured. It
is a book, not a new entry signal: it runs the three crypto rules that passed their tests together, at the sizes the
app already trades them, under the 5% open-risk limit of `config/risk.yaml`.

## The idea, from the evidence
- **Price-pattern intraday entries do not pay after costs.** Round 15 tested them again with information price bars do
  not carry (open interest and taker flow on BTC/ETH 1m bars; BTC impulses leading 555 alts; coin volume shocks;
  hourly long-short dispersion; the ICT Sweep trigger on 122,052 trades). Several signals beat random entries, but
  each one's gross edge was smaller than the round-trip cost: BTC/ETH breakout +0.091R gross against 0.098R costs, alt
  lead-lag +0.15% to +0.26% against 0.30%, ICT Sweep +0.07R over random against 0.12-0.15R costs. Ledger cause F4,
  for the tenth round.
- **The crypto edges that pass sit where someone is forced to trade:** a new listing's supply and early holders
  selling (Listing Decay Short), holders dumping a coin Binance will delist (Delisting Notice Short), and sellers of
  weekly volatility being paid for insurance (V36 condor).

## The rules (each one unchanged, each already in the app)
| Part | What it trades | Size | Status |
|---|---|---|---|
| [[Crypto Listing Decay Short]] | short new Binance perps as listing hype fades | 1% a trade, every signal (FLAT) | live in the bot |
| [[Crypto Delisting Notice Short]] | short a coin at the first hourly open 5+ minutes after Binance's delisting notice, 72 h, 2 ATR stop | 0.25%, every signal (FLAT since round 15) | paper, unpassed |
| V36 iron condor | weekly BTC/ETH 0.30/0.10-delta condor when DVOL >= its 365-day median | max loss 0.25% of equity | paper route (D-190) |

Book rule: a new trade is skipped when the open risk plus its own would pass 5% (`max_open_risk_pct`). Paper orders
skip portfolio limits (D-108), so the paper book takes every trade; a real account would not.

## Measured (out of sample for all three parts: 2024-07-01 to 2026-10-31)
`scripts/research/round15/lead_book/book.py`, results in `out/book.json`. Each trade books its R x its risk at its
exit, compounded; Monte Carlo = 5,000 draws of calendar weeks with replacement.

| Book | Trades taken | Total | Max drawdown | Monte Carlo total 5 / 50 / 95% | Max drawdown 5 / 50 / 95% | Chance of a loss |
|---|---|---|---|---|---|---|
| 5% cap, 1x costs | 308 of 468 | **+45.4%** | -8.7% | +7.3 / +45.2 / +95.8% | -18.1 / -9.7 / -5.6% | 2.1% |
| 5% cap, 2x costs | 308 of 468 | +26.2% | -10.6% | -7.1 / +26.1 / +70.6% | -22.8 / -12.0 / -6.7% | 10.5% |
| No cap (as paper runs it), 1x | 468 | +105.2% | -10.5% | +32.7 / +104.7 / +220.0% | -20.5 / -11.5 / -7.1% | 0.5% |
| No cap (as paper runs it), 2x | 468 | +63.1% | -14.4% | +6.4 / +62.4 / +152.0% | -24.8 / -13.7 / -8.2% | 2.9% |

The no-cap Monte Carlo rows are in `book.json` under `uncapped.r1.mc` and `uncapped.r2.mc` (same 5,000 weekly draws,
seed 15) since 2026-12-13.

- With the cap, the total depends on which same-time trade comes first: +30.6% to +53.8% over 50 orders (median shown).
- By part (5% cap, 1x): delisting short 97 trades +0.806R, +21.0%; listing short 121 trades +0.135R, +17.0%; V36 90
  trades +0.118R, +2.7%.
- By year (5% cap, 1x): 2024 H2 +1.9%, 2025 +15.3%, 2026 to October +23.7%.
- Without the cap, open risk peaked at 20.5% (2025-05-23); it was above 5% at 61% of entry and exit events.

## The case against
- The out-of-sample window is not clean. Rounds 7 and 8 each looked at the listing short's 2024-07 to 2026-11 window
  and round 11 rebuilt its trade list from it; round 10 read the delisting short's 2025-01 to 2026-10 trades and
  round 15 read 2023-26 (ledger Table C). A pass here earns a forward test, not a claim of edge.
- Two of the three parts are shorts on dying or new alts: squeezes and gaps through the stop (ANC 2022-05-13 lost
  112% without a stop). Funding usually pays the short but not always.
- The delisting short's design sample is 14 trades on 10 days, too few to judge it outside the validation years.
- V36 has no 2x-cost column; its 1x figure is used in the 2x book, which flatters that row slightly.
- The listing short gets crowded out by the cap first, because each of its trades risks 1% against 0.25% for the
  others. Changing that priority was not tested; choosing it now would use the window above.

## What the app does
Nothing new to switch on: the three parts already run. Round 15 fixed how the bot enters the delisting short
(D-195): it now starts a check at the tested entry instead of waiting up to an hour, and takes every signal outside
the picker. Judge the book in the forward-test brief by its three parts.

Related: [[2026-12-13 Strategies round 15]], [[Crypto research ledger]], [[Dev Board]].
