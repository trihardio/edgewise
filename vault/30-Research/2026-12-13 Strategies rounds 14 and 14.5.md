---
type: research
market: [idx, crypto]
tags: [research, backtest, idx, crypto, options, round-14, round-14-5, regime, paper-route]
source: claude
updated: 2026-12-13
---
# Strategies rounds 14 and 14.5: regime gates, a fast BTC bear label, option premium (2026-12-13)

Round 14 (2026-12-11, D-188) was asked by Rassam after round 13 changed nothing: "you need to rethink about how you are
going to approach this". Round 14.5 (2026-12-13): "do round 14.5. i want you to explore urself different ways you can
adjust the strategy ... i want to improve everything from the last round of testing. i want results too". Decision:
D-190. Code and full tables: `scripts/research/round14/` and `scripts/research/round14_5/`.

## What changed in the app
| Change | Where | Evidence (validation) | In-sample? |
|---|---|---|---|
| IDX daily rules enter only in the bull regime (G2) | `regime("idx") > 0` in 7 `strategies/idx-*.yaml` | book +263.8% vs +190.2% (2x: +230.7% vs +102.3%), DD −27.6% vs −34.6% | chosen before results; regime cells seen in round 14 |
| No crypto swing limit longs in a fast BTC bear | `regime.fast_bear`, `bot.limit_offers` | book +6.93 pp (2x +5.84 pp); design +4.17 pp | no: label chosen on 2020-21 only |
| V36 weekly BTC/ETH iron condor on paper | `forwardtest/options.py` | +0.060R (167), prints +0.118R (86) | no (round 14 design/validation) |
| [[IDX Recovery Leaders]] on paper | `strategies/idx-recovery-leaders.yaml` | +0.917R (353), design +0.668R (99) | no (pre-registered) |

Both paper rules are **unpassed forward tests** (D-188): 0.25% risk, every signal, killed at −5R or 30 trades below 0R.

## Round 14 (2026-12-11), the starting point
- **The regime label** (`data/regime.py`, D-188): bull = index close > SMA200 and SMA50 > SMA200; bear = both below;
  mixed otherwise. IHSG for IDX, BTCUSDT daily for crypto.
- **W1 IDX bear book:** 16 versions (capitulation, breadth thrust, USD/IDR exporters, dividends, relative strength),
  none passes; 46 of 48 random-entry controls negative in bear: cash is the bear book. v10 and Alt v4 lost −0.33R and
  −0.34R a trade in the 2026 bear.
- **W2 crypto bear book:** 32 versions, none passes. The SMA200 label lags: BTC had already fallen 10-47% in the 60
  days before each bear label and rose while labelled bear in 3 of 6 episodes.
- **W3 options:** selling premium every week loses after costs (18 always-sell versions −0.017 to −0.090R). Selling
  only when DVOL ≥ its trailing 365-day median works: V36 passes the paper route (by year 2021 +0.256R, 2022 +0.257,
  2023 +0.110, 2024 +0.009, 2025 +0.044, 2026 +0.188; bear cells +0.176R).
- **W4 IDX closing-auction markdown:** real but too small (best +0.53% net a trade), negative at 2x costs; buying the
  next open loses −0.76 to −1.41R. Nothing passes design; the validation window stays unread.

## Round 14.5 A: IDX (26 versions, engine trades, matched W1 exactly)
Book: 7 daily rules, Rp 100 m, 1% risk, `config/risk.yaml` limits, one position per stock. "Beats" = share of 50
random same-day orders where the version beats the unchanged book.

| Version | Validation 1x / 2x | Max DD | Design 1x / 2x | Beats (val / design) |
|---|---|---|---|---|
| Unchanged | +190.2% / +102.3% | −34.6% | +220.9% / +85.4% | |
| **G2 `regime > 0` (wired)** | **+263.8% / +230.7%** | −27.6% | **+262.5% / +144.6%** | 0.76-0.92 / 1.00 |
| G1 `regime >= 0` | +198.7% / +141.0% | −22.9% | +250.7% / +102.4% | 0.84-0.88 / 0.94-0.98 |
| W1 all calls (in-sample) | +251.9% / +180.6% | −22.1% | +218.1% / +102.6% | 0.72-0.76 / 0.68-0.78 |
| Faster IHSG label (SMA20/50) | +167.3% / +67.0% | | +135.1% / +33.1% | design 0.00 |
| `breadth(50) > 0.5` on v10/Alt v4/Calm/Elliott | +18.7% / −14.2% | | | hurts |
| Exit when the label turns bear | +123.7% / +66.7% | | +201.6% / +98.9% | worse than G1 |
| Half risk 5% below the equity peak | +111.1% / +42.4% | | +169.4% / +64.8% | hurts |

Bear episodes (2018 / 2019-20 / 2022-23 / 2025 H1 / 2026), unchanged book: −4.4 / −4.5 / −11.0 / +5.5 / −7.0%.
Recovery finding: trades signalled within 60 sessions after a bear earn +0.467R at 2x in validation; all other trades
−0.008R. That is the source of [[IDX Recovery Leaders]].

Hourly book (8 v3 rules): loses at 2x costs in both windows (Kaggle 2020-23 −61.0%, app 2024-26 −36.0%). W1's calls
turn it positive, in-sample by construction; no change, because D-187 kept them scanning by Rassam's choice.

## Round 14.5 B: crypto (25 versions)
8 faster BTC labels pre-registered; one chosen on 2020-21 data by one criterion: **L3, BTC 30-day return below −15%**.
Mean lag at turning points 13 days in design (shared label 32) and 25 in validation (shared 72).

| Book (100,000; limit plans 0.3%, LDS 1%, DNS 0.25%) | Design 2020-21 | Validation 2022-26 |
|---|---|---|
| Unchanged, 1x / 2x | +34.59% / +23.93% | +107.18% / +57.47% |
| No swing longs in L3 bear, 1x / 2x | +38.76% / +28.19% | +114.11% / +63.31% |
| Max DD 1x, before → after | 6.51 → 8.12% | 9.14 → 9.14% |

The gain comes on the 237 L3-bear days (13% of days); it holds at cuts −10% and −20%. Not wired: W2's switch calls
(+33.2 pp validation but −24.7 pp design), shorts-only in bear (−26 pp), Listing Decay sizing by label (−66.7 pp).
New rules: none passes; the closest, a rally-fade short on L3-bear days, is −0.107R without its best 3 coins and 10 days.

## Round 14.5 C: options (12 versions)
- V36 sits on a thin plateau: all 10 neighbours (short delta 0.25-0.35, wing 0.05-0.15, DVOL cut 45th-55th
  percentile) positive at 1x in design, validation and prints; at 2x the neighbourhood spans −0.081 to +0.031R.
- Deribit's combo rule would halve entry fees (+0.012R a trade), but there is no iron-condor combo book listed today.
- Forward odds after 30 trades, validation pricing: promotion due 18%, stopped 26%, running 56% (prints pricing 38% /
  10% / 52%). Total R after 30 trades, 5th / 50th / 95th percentile: −3.2 / +1.9 / +6.3. About 37 weeks to 30 trades.
- Positive in all four finished crypto bear windows (+0.18% to +1.75% of equity at 0.25% risk).

## Faults found
- `batch.demo_account` breaks same-day ties by symbol order: the app's IDX demo returns depend on the alphabet
  (unchanged book +190% in symbol order, median of 50 random orders +117%, 5th-95th +46% to +220%).
- The shared crypto symbol list lacks 23 coins (JUP, W, G, T …) since 2024; Binance returns flat zero-volume bars for 9
  delisted perps.
- The paper route's kill rule, checked at every trade from 30 on, stops a true +0.06R edge in 41% of runs by trade 60.
- `lowest(regime("idx"), N)` counts the stock's own bars, not IHSG sessions.
- Deribit option prints start 2024-11-21; real book fills are unmeasured.
