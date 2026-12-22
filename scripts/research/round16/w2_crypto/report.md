# Round 16 W2 (crypto): report

## Verdict
**No new crypto rule passes. Nothing goes to the paper route from W2.** 27 versions in 4 route-C families
(budget 40), 2 finalists (both F2), each read once on validation, both failed. The one measured improvement is a
sizing lever for the existing Crypto Forced-Flow Book, and it is in-sample: equal risk contribution (Listing Decay
Short 1% -> 0.26%, V36 condor 0.25% -> 1%, Delisting Notice Short 0.25%) takes the book from +45.4% to +58.0% at 1x,
max drawdown -8.7% -> -5.5%, Monte Carlo 5th percentile +7.3% -> +25.3%, 2x +24.7% -> +34.6% (2024-07..2026-10).
Recommended only after V36's own paper record reaches its promotion line (changes.md 1).

Part A (`calls.md`): the live crypto loss is the watch-only rows. 48 trades on retired strategies (ICT Sweep CISD
POI 47, Donchian 1) lost -18.16R in 3 days; the whole crypto book is -5.33R. Every one of the 282 calls was made in a
fast BTC bear, so the paper sample speaks for one tape only.

Why the "huge improvement" did not come, in the owner's A-B-C terms:
- A = trade the minutes (1/10/15/30m). B = in 24/7 crypto the intraday move from any anchor has no follow-through
  beyond costs: F1 gross -0.05% to +0.02% a trade, F4 -0.07% to +0.03%, against a 0.14% round trip; the paper's SPY
  edge rests on the US cash session's open/close flows, which BTC does not have. C taken: a payoff with no
  direction call (F2) and the book (F3).
- A = sell premium only when implied vol is rich against our forecast. B = the ratio DVOL / forecast vol is not
  stationary: it sat higher in 2021-22 than after, so a design threshold fired 130 times in design and 25 in four
  validation years. Next C: a trailing (self-adapting) percentile of the ratio, as V36 does for DVOL (not run here:
  chosen after a validation read).
- A = grow the book's return. B = the 5% open-risk cap skips a third of the book's trades at current sizes.
  C taken: equal risk contribution, which keeps 96% of trades under the same cap.

## Pre-registration and deviations
`PREREG.md`, sha256 `ae25e589dddf356f847bb5eebe503bfc4662f0906be69ff6e7b66f18370fb0d2` (`PREREG.sha256`), written
before any Part B result. `DEVIATIONS.md` items 1-8, each written before the result it touches: F1 entry beyond the
trailing level (1); SOL data fill (2); F2 2x cost and forecast spec (3, 4); F1 round 2 skipped, then two cell-picked
versions V13/V14 run and labelled as such (5, 5b); F2 finalists and V25 excluded as a V36 subset (6); F4 round 2
skipped (7); the book's 2x uses V36's real 2x R (8).

## Data
- BTC/ETH perp 1m: round 13 cache 2020-01-01..2026-12-10, no gaps > 5 min. SOL perp 1m: data.binance.vision
  2020-09-14..2026-12-10 (`fetch_sol.py`), 3,281,340 bars, 0 zero opens, flat bars <= 0.34% (2020) and <= 0.02% after,
  gaps 0 after filling 5 days the monthly zips miss (fault in the archive). Funding: shared caches (real stamps).
- BTC spot daily (Part A regime): Binance REST, 3,414 days 2017-08-17..2026-12-21, 0 zero opens, 0 flat bars.
- Options: round 14 W3 engine M trades (`m_trades.csv.gz`) and its Deribit perp/DVOL caches.
- Validation years 2023-26 were read by earlier rounds for other rules (Table C). The F3 window was read by round 15.

## Simulator proof and causality (`checks.py`, `test_phase2.py`)
- F1's walker vs the round 15 W1 walker (reconciled to the official engine via round 13) on 706 V09 BTC trades of
  2021, stop placed at the same price: |net difference| max 1.7e-13 R. F4 uses the W1 walker itself.
- Causality: bars after the decision replaced by garbage; F1's UB, VWAP and close at the mark and F4's band, move and
  breach flag are unchanged.
- F2 uses round 14's engine M trades unchanged (reconciled there to real prints: credit 0.98x, mean R 0.114 vs 0.118).

## Every version (design; 1x unless stated; R = net / stop distance; per year = trades a year, 3 coins)
| V | trades | days | win | BE win | mean R | 2x | PF | gross % | boot 5th | per yr |
|---|---|---|---|---|---|---|---|---|---|---|
| V01 30m, VWAP trail (paper) | 8465 | 1054 | 0.223 | 0.270 | -0.069 | -0.160 | 0.78 | -0.008 | -0.096 | 2860 |
| V02 15m | 12315 | 1065 | 0.197 | 0.265 | -0.094 | -0.197 | 0.68 | -0.024 | -0.116 | 4161 |
| V03 10m | 15337 | 1071 | 0.181 | 0.258 | -0.102 | -0.213 | 0.64 | -0.024 | -0.121 | 5182 |
| V04 1m | 45840 | 1079 | 0.121 | 0.382 | -0.296 | -0.353 | 0.22 | -0.045 | -0.512 | 15488 |
| V05 1m-close trail | 13337 | 1054 | 0.153 | 0.238 | -0.089 | -0.175 | 0.58 | -0.050 | -0.103 | 4506 |
| V06 band only | 7876 | 1054 | 0.214 | 0.253 | -0.067 | -0.164 | 0.80 | -0.001 | -0.102 | 2661 |
| V07 stop entry | 15719 | 1080 | 0.222 | 0.284 | -0.083 | -0.195 | 0.72 | -0.014 | -0.104 | 5311 |
| V08 US 13:30 anchor | 2205 | 762 | 0.293 | 0.325 | -0.053 | -0.162 | 0.86 | +0.001 | -0.102 | 745 |
| V09 fixed 2R | 5764 | 1054 | 0.381 | 0.418 | -0.083 | -0.181 | 0.86 | +0.018 | -0.118 | 1948 |
| V10 cost gate | 8069 | 1051 | 0.227 | 0.268 | -0.057 | -0.137 | 0.80 | -0.007 | -0.083 | 2726 |
| V11 90-day band | 7076 | 942 | 0.217 | 0.263 | -0.065 | -0.143 | 0.78 | -0.005 | -0.091 | 2572 |
| V12 15m + 1m trail | 18943 | 1065 | 0.143 | 0.240 | -0.101 | -0.198 | 0.53 | -0.046 | -0.114 | 6400 |
| V13 V01 mixed+fast (cell pick) | 413 | 56 | 0.242 | 0.194 | +0.091 | +0.019 | 1.33 | +0.177 | -0.133 | - |
| V14 V01 Mondays (cell pick) | 1242 | 152 | 0.269 | 0.234 | +0.058 | -0.032 | 1.21 | +0.193 | -0.017 | - |
| V41 breach, cont., 2R | 15395 | 1089 | 0.404 | 0.447 | -0.083 | -0.205 | 0.84 | +0.006 | -0.101 | 5168 |
| V42 breach, cont., 4h | 13764 | 1089 | 0.385 | 0.430 | -0.093 | -0.221 | 0.83 | -0.014 | -0.115 | 4621 |
| V43 breach, fade | 23997 | 1089 | 0.395 | 0.486 | -0.202 | -0.369 | 0.69 | -0.070 | -0.217 | 8056 |
| V44 breach, limit retest (fill 68%) | 12655 | 1089 | 0.388 | 0.415 | -0.063 | -0.169 | 0.89 | +0.032 | -0.083 | 4248 |

F2 (R = pnl / max loss; controls: (a) random days, (b) shifted 1-7 days, 200 draws each):
| V | period | trades | win | BE win | mean R | 2x | PF | boot 5th | no best 10 wk | ctrl a | ctrl b |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V21 IC .30/.10 7d daily, ratio >= med | design | 130 | 0.715 | 0.630 | +0.076 | +0.032 | 1.48 | +0.007 | +0.020 | -0.000 | +0.030 |
| V21 | validation | 25 | 0.640 | 0.662 | -0.017 | -0.061 | 0.91 | -0.160 | -0.294 | -0.038 | -0.046 |
| V22 ratio >= p67 | design | 96 | 0.635 | 0.614 | +0.018 | -0.026 | 1.09 | -0.068 | -0.077 | -0.010 | +0.041 |
| V23 IC .20/.05 7d | design | 130 | 0.815 | 0.749 | +0.038 | +0.013 | 1.48 | -0.003 | +0.016 | -0.015 | +0.003 |
| V24 V21 on Fridays | design | 81 | 0.753 | 0.634 | +0.106 | +0.064 | 1.76 | +0.011 | +0.017 | -0.031 | +0.044 |
| V24 | validation | 4 | 0.500 | 0.663 | -0.167 | -0.223 | 0.51 | -0.478 | - | -0.049 | -0.092 |
| V25 V24 + V36 filter | design | 34 | 0.824 | 0.388 | +0.253 | +0.213 | 7.36 | +0.165 | +0.152 | -0.059 | +0.057 |
| V26 IC .30/.10 28d | design | 32 | 0.656 | 0.638 | +0.013 | -0.001 | 1.09 | -0.117 | -0.293 | -0.052 | -0.000 |
V21 validation by year: 2023 11 trades +0.061, 2024 12 -0.086, 2025 1 +0.201, 2026 1 -0.252. V24: 2023 3 -0.342,
2024 1 +0.357. V21 shares no entry with V36; V24 shares 34 of 81 design entries with V36.

F3 (book, 2024-07-01..2026-10-31, cap 5%, median of 50 same-time orders, weekly block bootstrap 5,000):
| V | risk LDS / DNS / V36 | taken | 1x total | max DD | MC 5/50/95 | P(loss) | 2x total | 2x DD |
|---|---|---|---|---|---|---|---|---|
| current | 1.00 / 0.25 / 0.25% | 308 of 468 | +45.4% | -8.7% | +7.3 / +45.2 / +95.8 | 2.1% | +24.7% | -10.7% |
| V31 quarter Kelly | 1.00 / 0.25 / 1.00% | 273 | +42.5% | -8.4% | +7.6 / . / . | . | +20.9% | -11.3% |
| V32 equal risk | 0.26 / 0.25 / 1.00% | 448 | +58.0% | -5.5% | +25.3 / +57.1 / +99.8 | 0.0% | +34.6% | -7.4% |
| V33 regime off-cells | no cell qualifies | 308 | +45.4% | -8.7% | as current | | +24.7% | |
V32 by year at 1x: 2024 (H2) +1.0%, 2025 +25.5%, 2026 +24.7% (current: +1.9 / +15.3 / +23.7). DNS design has 14
trades, so its size stays 0.25% (pre-registered). Design means: LDS +0.243R (194), DNS +1.68R (14), V36 +0.257R (47).

## Regime-first (design cells, mean R)
- F1 V01: bear -0.081 (2,550) / bear+fast -0.057 (1,064) / bull -0.084 (3,545) / bull+fast -0.028 (172) / mixed
  -0.069 (721) / mixed+fast +0.091 (413). Sides: long -0.061, short -0.076. Weekdays: Monday +0.058, all others
  -0.015 to -0.163. V08: only mixed (non-fast) positive, +0.039 (232).
- F4 V41: every cell -0.033 to -0.101. V44: only bull+fast +0.042 (270); others -0.048 to -0.089.
- No gate chosen on design survives its own bootstrap (V13, V14 above), so none is used.

## Controls, Monte Carlo, demo account, grade B
- F1/F4: no version had a positive design mean before cell picking, so controls were not drawn (a rule below zero
  cannot beat them by a margin). F2: both finalists beat both controls in design; in validation V21 (-0.017R) still
  beat random (-0.038R) and shift (-0.046R) but lost money on 25 trades, and V24 had 4 trades.
- Finalists' Monte Carlo and demo account: not applicable (both F2 finalists fail validation on trade count and sign).
  The book's Monte Carlo and account are in the F3 table (it is the demo account: 100,000 at the stated risks).
- Grade B (`backtest_gates`: 100 trades, PF 1.3, DD 25%, +0.15R, OOS/IS 0.5, 2x, dd95 35%): no W2 rule reaches it.
  V21 design PF 1.48 but +0.076R (< +0.15R) and validation 25 trades; V24 design +0.106R on 81 trades. The book is not
  a single rule and is not graded.
- Win rate vs break-even: F1 18-29% vs 25-38% (trend capture: small wins rare, never paid); F2 V21 design 71.5% vs
  63.0% (above 60% and above break-even in design, 64% vs 66% in validation).

## Failed families: cause in one line, next route
- F1 noise bands: 24/7 crypto has no session open/close flow, so a move beyond the same-minute noise band does not
  continue (gross ~0 on every timeframe 1m-30m). Next: only where a real session exists for crypto - CME BTC futures
  hours or the US cash open with ETF flows - and only if the gross is several round trips on design.
- F2 IV-rich condors: the DVOL / forecast ratio shifted after 2022; a fixed design threshold stops firing. Next: a
  trailing 365-day percentile of the ratio (self-adapting like V36's F2), pre-registered in a new round.
- F3 book: no failure; the sizing gain is in-sample. Next: wire when V36's paper record earns it.
- F4 forecast-band breach: the band is calibrated (82-83% coverage on design) but a breach is not a direction signal.
  Next: use the breach as a VOLATILITY signal (option structures), not a price signal.

## What could not be tested
- Daily-expiry option structures (no 1-day pricing engine; Deribit prints only from 2024-11).
- Alt coins for F1/F4 (one round trip is 0.30% on alts; with BTC/ETH/SOL gross at ~0 they cannot pay it). Phase 2
  can run them through `phase2.py`.
- Lead's SOURCES picks: (1) volatility targeting of a daily trend book: the book has no daily trend part (Donchian
  retired); not run. (2) Delta-neutral basis carry: A56 measured 4-31% a year by year on BTC; the paper broker has no
  two-leg position (it would need a spot leg plus a perp leg booked as one position with funding credited); not run.
  (3) Sunday-to-Monday gate: run as V14, fails design bootstrap and 2x.

## Data faults and bugs
- data.binance.vision SOLUSDT 1m monthly zips for 2022-02 and 2022-03 miss 2022-02-26..28 and 2022-04-01..02; the
  daily zips have them.
- Round 15 book's 2x used V36's 1x R; corrected here (current book 2x +26.2% -> +24.7%).
- Paper ledger faults: see calls.md.

## For phase 2
No finalist passed; the best candidate per family is callable. Module `phase2.py` (this folder), parameters in
`params/*.json`, wiring check `test_phase2.py` (run_f1 reproduces V01's BTC trades exactly; run_f4 matches 593 of 604).
- `run_f1(params, bars_by_symbol, start, end, funding_by_symbol=None, regimes=None, k=1.0)` with `params/F1_V01.json`
  (the paper, adapted), `F1_V08.json` (best round 1 design mean), `F1_V14.json` (Monday gate). Bars: 1m, UTC index,
  columns open high low close quote_volume. Warm-up: `look` + 1 = 15 days (91 for look 90). Needs full UTC days.
  `regimes` = `f1lib.regimes()` frame (optional). Slippage: `slip` or `slip_by_symbol` (alts 0.0010, memes 0.0100 per
  the cost table).
- `run_f4(params, ...)` with `params/F4_V44.json`. Bars: 1m, same columns. Warm-up: 8 days (the 168-hour feature).
  Uses the BTC design weights `w` for every coin (a coin listed after 2022 has no design data of its own). The limit
  version needs a tick per symbol (`tick_by_symbol`; default 1e-5 x the median close, stated).
- F2 cannot run per coin: it needs Deribit option prices (BTC and ETH only in the engine). F3 is a book of three
  event parts, not a per-coin rule.
- Small coins: F1's band needs 14 prior full days of 1m bars; zero-volume minutes leave VWAP flat (it then trails the
  band). Costs at alt and memecoin slippage are 2-5x the majors' 0.14% round trip against a design gross of ~0.
