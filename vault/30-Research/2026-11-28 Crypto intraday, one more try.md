---
type: research
status: draft
market: crypto
tags: [research, crypto, intraday, backtest, point-in-time, holdout, trend, pullback]
source: claude
updated: 2026-11-28
---
# Crypto intraday, one more try (2026-11-28)

Rassam asked for one crypto **intraday** strategy (15m to 4h bars, held minutes to a couple of days) that reaches
grade C honestly, knowing the likely answer is no. Follows [[2026-11-28 Crypto strategy lab]] (D-094: every frequent
15m-4h idea lost after about 0.4% round-trip costs; every short lost) and
[[2026-11-28 Crypto strategies round 2, survivorship-free]] (D-103: only daily long trend and daily Crash Rebound hold
on point-in-time coins; the 4h Capitulation rebounds lost on the full history).

## Protocol (written before any result)

### Hypothesis
Standalone intraday patterns lost because a 15m-4h move is small next to the costs and there was no edge under them.
The one edge measured is the daily long trend (Donchian v3: BTC above its 200-day, a fresh 20-day breakout). So an
intraday entry should sit on top of that daily trend, and aim at moves several times the costs: buy the end of a 4h
pullback while the coin is in a daily breakout trend, target 3 times the stop (at least +3% net), out within 2 days.

### Candidate A, pre-declared (file `scripts/research/crypto_intraday_specs/a0_base.yaml`)
4h bars, long only, Binance spot coins. Signals on the bar close, fill at the next bar's open.
- **Regime** (Donchian v3's daily rules written on 4h bars; 120 bars = 20 days, 60 = 10 days, 1200 = 200 days):
  a 4h close above the prior 20-day high (`prev(donchian_upper(120), 1)`) within the last 10 days; close above the
  prior 10-day low (v3's exit level); close above the 50-day EMA (`ema(close, 300)`); BTC above its 200-day average
  (`btc('close > sma(close, 1200)')`).
- **Trigger** (one): `crosses_above(close, ema(close, 20))`: the 4h close reclaims the 4h EMA 20 after a close under
  it (the pullback ends).
- **Target size rule:** `4.5 * atr(14) > 0.034 * close`: the 3R target is at least +3.4% gross (about +3% net).
- **Confluences, 2 of 3:** volume above its 20-bar average; close in the top 40% of the bar; BTC's 4h close above its
  4h EMA 20.
- **Exit:** stop 1.5 ATR(14) of the 4h bar, target 3R, time stop 12 bars (2 days). No other exit.
- **Why the 50-day EMA and not v3's 100-day:** the Screener's Setup Watch loads 499 4h bars per coin (`scan.BARS`) and
  `ema` needs `n` bars to warm up, so a 600-bar EMA would never fire live. `btc()` loads BTC's whole history, so the
  1200-bar BTC average works live.

### Candidate B: not tested (reason measured on seen data)
A 4h, 2-day version of the daily Crash Rebound needs most of that strategy's edge to come in its first 2 days. On its
design set (157 trades, D-094 coins inside the D-094 window) the trade averages +0.23R; marked at the close of day 1
it is +0.12R and at day 2 +0.10R gross, about +0.06R after costs at its daily stop size. That is under the +0.15R
selection bar before any 4h change, and the 4h rebound family (Capitulation v1 and v2) already lost on 2,592 holdout
trades. So no second candidate.

### Data
Round 2's bars, unchanged: Binance spot 4h klines from data.binance.vision (delisted pairs included) for the 363 pairs
that were ever in the point-in-time (PIT) top 40, plus BTCUSDT; funding charged at 0.01%/8h. Halts longer than 1 day
split a listing. Bar sanity re-run today (`crypto_pit_data.py sanity --tf 4h --members`), same as round 2: flat bars
at most 0.017% (2018), zero or missing prices 0, zero volume at most 0.017%, open = close 0.3-4.0% (sub-cent coins
move in ticks; highest in 2026), gaps over 4h 55-117 a year in 2018-2020 (exchange maintenance), 0-3 after.

### Sets (round 2's split for 4h intraday specs, unchanged)
- **Design (seen):** the 40 coins of the D-094 Capitulation Reversal batch (job `99b414f19693`) in the months they
  were PIT members, entries 2024-12-08 to 2026-11-26. 1.97 years.
- **Holdout (clean for the 4h layer):** every other PIT trade: other coins at any time, and every coin before
  2024-12-08. Trades per year over 2017-08-17 to 2026-11-27 (9.28 years).
- Not clean: the regime is Donchian v3's, and v3's own holdout result is known (positive, mostly 2020-21). A holdout
  pass can partly inherit it. The 4h timing layer is the only new part.

### Engine and grade (shared code, unchanged)
Round 2's harness `scripts/research/crypto_round2.py`: per coin `batch.stock_spec` in intraday mode (crypto costs:
0.1% taker a side, 10 bps slippage alts, 2 bps BTC/ETH, funding 0.01%/8h; caps 15 days hard, 5 soft, under the
spec's 12-bar time stop) and `engine.run` at 1x and 2x costs; pooled stats, demo account (full-precision prices) and
per-year table from `batch.detail`; grade from `grade.grade_result` with the coin-clustered test. Design set is the
in-sample side for the holdout grade.

### Variant budget and selection (fixed now)
At most 15 design-set specs in all, base included, each counted, chosen on the design set only. The planned ones (one
change each from A0): stop 1.0 ATR; stop 2.0 ATR; target 2.5R; time stop 6 bars; no confluences; trigger = a close
above the prior 6-bar high after a close under the EMA 20 in the last 6 bars; v3's 100-day EMA (ema 600, informative
only: it cannot fire live). Remaining slots only for combining changes that each helped.

A variant is eligible if on the design set it has at least 100 trades, expectancy at least +0.15R, profit factor at
least 1.3 and a positive 2x-cost expectancy, and its trades a year are at least half of A0's (unless its demo return
beats A0's by 25%). The kept version is the eligible one with the highest demo return, if it beats A0's by at least
10% (relative), or is within 10% with a demo drawdown at least 3 points smaller; ties go to grade, then win rate.
If no variant is eligible, A0 goes to the look unchanged.

### Pass rule (fixed now, before the look)
One holdout look for the frozen version. It **passes** only if all hold:
1. holdout grade C or better under `grade.py`, with at least 100 holdout trades;
2. holdout expectancy positive at 2x costs;
3. holdout demo account return positive;
4. design-set expectancy positive at 1x costs (an edge that loses in the latest two years is no use to trade next).
Reported beside it: per-year expectancy and demo, the result without the best 5% of coins, the share of trades netting
+3% or more, trades a year, and the overlap with Donchian v3 (share of the candidate's PIT trades that start inside a
v3 PIT trade on the same coin).

A pass makes it a forward-test candidate, not a proven edge. A fail gets `status: rejected` with a one-line reason.

## Design-set results (seen data, before the holdout look)
D-094 Capitulation coins in their PIT member months, entries 2024-12-08 to 2026-11-26 (1.97 years). Demo = the $10k
account under `config/risk.yaml`. "+3% net" = share of trades netting at least +3%.

| Spec | Change from A0 | Trades | Per year | Win % | Exp R | PF | 2x cost R | Demo | Demo DD | Avg win | +3% net |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **A0** | pre-declared | 527 | 267.7 | 29.8 | -0.28 | 0.55 | -0.39 | -32.0% | -33.5% | +5.5% | 16.3% |
| a1_stop1 | stop 1.0 ATR | 560 | 284.5 | 25.0 | -0.35 | 0.56 | -0.49 | -38.9% | -39.6% | +5.7% | 16.8% |
| a2_stop2 | stop 2.0 ATR | 502 | 255.0 | 31.7 | -0.23 | 0.54 | -0.32 | -32.4% | -34.7% | +5.3% | 16.9% |
| a3_rr25 | target 2.5R | 519 | 263.7 | 30.6 | -0.27 | 0.55 | -0.38 | -33.4% | -34.5% | +5.2% | 17.1% |
| a4_time6 | time stop 6 bars | 589 | 299.2 | 34.1 | -0.23 | 0.54 | -0.33 | -23.2% | -27.1% | +3.8% | 13.6% |
| a5_noconf | no confluences | 629 | 319.5 | 30.7 | -0.26 | 0.57 | -0.37 | -36.8% | -38.7% | +5.4% | 17.0% |
| a6_hi6 | trigger: close above the prior 6-bar high after a dip under the EMA 20 | 386 | 196.1 | 26.4 | -0.29 | 0.58 | -0.39 | -28.1% | -29.2% | +6.2% | 16.1% |
| a7_ema600 | v3's 100-day EMA (not live-usable) | 473 | 240.3 | 31.1 | -0.26 | 0.58 | -0.36 | -28.2% | -29.9% | +5.4% | 16.7% |

Every spec is F on the design set. Why A0 loses (its 527 trades): half are stopped out (263, -1.08R each) inside the
2 days, 28 (5%) reach the 3R target, 236 (45%) end on the time stop at +0.23R on average. The median stop is 4.5% of
price, so the 0.4% round-trip costs are about 0.11R; before costs it is still about -0.18R. The median best move
(MFE) is +0.65R; 3.8% of trades ever touch +3R. The 4h EMA-20 reclaim inside a daily breakout trend is not followed by
a move up within 2 days on these coins in 2024-2026; changing the stop, target, hold, trigger or confluences moves
expectancy by at most 0.06R.

**Variants counted:** 8 specs of the 15 allowed (A0 + 7 planned). None is eligible (the bar is +0.15R), so no
combinations were run and the remaining 7 slots are unused.

## Frozen version and the look
Frozen: **A0 unchanged** (`scripts/research/crypto_intraday_specs/a0_base.yaml`). Pass rule 4 (design expectancy
positive) already fails, so A0 cannot pass whatever the holdout shows. It still gets its one look, written down here
first, so the record shows whether the idea paid in other years (2017-2024, and coins that left the top 40).

## Verdict: null
**No crypto intraday strategy reached grade C.** Candidate A (filed as [[Crypto Intraday Trend Pullback]],
`status: rejected`) is F on the design set and F on its one clean holdout look, and fails all four parts of the pass
rule. Nothing here is a forward-test candidate. The live crypto book stays the daily set from D-103 (Donchian v3, v1,
Crash Rebound).

## Holdout look (one, A0 unchanged)
Every number from `data/results/research/crypto_intraday/final.json` (`scripts/research/crypto_intraday_report.py`
re-reads the cached trades of the look; demo with full-precision prices).

| Set | Trades | Per year | Win % | Exp R | PF | 2x cost R | Demo | Demo DD | Avg win | +3% net | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Design (seen) | 527 | 267.7 | 29.8 | -0.28 | 0.55 | -0.39 | -32.0% | -33.5% | +5.5% | 16.3% | F 17.5 |
| PIT top 40, all | 3,994 | 430.5 | 37.5 | -0.09 | 0.83 | -0.18 | -64.2% | -74.3% | +7.0% | 24.9% | F 17.5 |
| **Clean holdout** | **3,467** | **373.7** | **38.7** | **-0.06** | **0.88** | **-0.15** | **-59.7%** | **-67.4%** | +7.2% | 26.2% | **F 17.5** |
| Holdout without its best 5% of coins | 2,770 | 298.5 | 36.9 | -0.12 | 0.79 | -0.20 | -70.4% | -74.7% | +7.4% | 25.3% | F 17.5 |

The best 5% of holdout coins by total R (11 of 206): LINK, MATIC, BTC, ZIL, TRX, THETA, VET, BAT, ETH, DOGE, LEND.
Holdout gates failed: profit factor, drawdown (1%-path -92%), expectancy, holdout/design ratio, 2x costs; only the
trade count passes. The demo account took 1,658 of the 3,467 holdout trades (the 5% open-risk cap skips the rest).

Pass rule: 1 (grade C+) fails, 2 (2x costs positive) fails, 3 (demo positive) fails, 4 (design positive) fails.

### By year (trades / expectancy R / demo-account return that calendar year)
| Set | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|
| Holdout | 259 / -0.23 / -22% | 807 / +0.01 / +38% | 803 / -0.01 / -32% | 0 / - / +1% | 685 / -0.09 / -23% | 718 / -0.07 / -17% | 152 / -0.19 / -7% | 43 / -0.37 / -9% |
| PIT | 259 / -0.23 / -22% | 807 / +0.01 / +38% | 803 / -0.01 / -32% | 0 / - / +1% | 685 / -0.09 / -23% | 766 / -0.08 / -26% | 478 / -0.27 / -18% | 196 / -0.26 / +2% |
| Design | | | | | | 48 / -0.32 / -12% | 326 / -0.30 / -24% | 153 / -0.23 / +2% |

No trades in 2017-2018 or 2022: BTC's 4h close was above its 1200-bar (200-day) average on 2% of 2018's bars and on
none of 2022's (the average is ready from 2018-03-06). Even 2020 and 2021, when Donchian v3 made +2.05R and +0.55R a
trade on the holdout, this entry was flat (+0.01R, -0.01R). The demo's +38% in 2020 is the account's luck in which
trades it had room for, not an edge: the average trade that year is +0.01R.

### Overlap with Donchian v3
Share of the candidate's trades that start inside a Donchian v3 trade (PIT, same coin): **48.2%** of PIT trades
(1,926 of 3,994) and **46.1%** of holdout trades (1,598 of 3,467). It is less than the regime suggests because the
4h breakout (a 4h close over the prior 20-day high) fires more easily than v3's daily close, the coin filter is the
50-day EMA rather than the 100-day, and v3 also needs 3 of 5 confluences. **Inside v3 trades it loses too:** holdout
-0.05R (1,598 trades), outside -0.07R (1,869); PIT -0.08R inside, -0.11R outside. So it does not work as an intraday
entry on Rassam's live v3 coins either.

## What failed, and why
- Half the design trades hit the 1.5 ATR stop inside 2 days, 5% reached 3R, and the median best move was +0.65R.
  Before costs it is still about -0.18R (design). The 4h EMA-20 reclaim is noise inside the trend, not a turn.
- The daily trend's edge is in the tail: a few coins that run for weeks (v3's average win is +67% on the holdout). A
  2-day slice of a trend carries none of that tail, and the 3R target at 4h scale (median stop 4.5%, so about +13%)
  is hit too rarely to pay for the stops.
- No change rescued it: stop width, target, hold length, trigger and confluences moved design expectancy by at most
  0.06R. The lead's hypothesis (intraday timing on top of the daily edge) is answered: on these data, no.

## Count of tests
- Design-set specs: 8 of the 15 allowed (A0 and 7 one-change variants); all in
  `data/results/research/crypto_round2/runs.jsonl` (labels `intraday-a0`, `variant`). No combinations (none eligible).
- Holdout looks: 1 (A0, `data/results/research/crypto_round2/looks.json`, label `intraday-a0-look`). The report
  script re-read the cached look trades; it is not a second look.
- Candidate B: not run. One design-set measurement on the daily Crash Rebound's cached trades (its first-2-day R)
  decided that, seen data only.
- No official batch (rejected; the brief asks for none).

## Caveats
- The regime is not clean: it is Donchian v3's, chosen on the D-094 coins over 2018-2026, and v3's holdout result was
  known. This would flatter a pass; it does not change a fail.
- The 4h regime approximates v3's daily rules (4h closes, 50-day EMA). Variant a7 with v3's 100-day EMA was -0.26R
  on the design set, so the approximation is not why it lost.
- Spot bars with a flat 0.01%/8h funding charge, not perp bars; 10 bps slippage for alts at every size.
- 1h bars were not fetched: the 4h version fails before costs, and a 1h version has smaller moves against the same
  costs. Shorts were not tried (every crypto short lost in D-094 and round 2).
- The demo account ignores the 15% drawdown halt in `config/risk.yaml`; every account here would have hit it.

## Files
- Pre-declared spec and variants: `scripts/research/crypto_intraday_specs/` (`a0_base.yaml`, `a1_stop1` ... `a7_ema600`);
  runner `scripts/research/crypto_intraday_variants.py`; tables `scripts/research/crypto_intraday_report.py`
  (`data/results/research/crypto_intraday/final.json`). Harness and data: round 2's (`crypto_round2.py`,
  `crypto_pit_data.py`), unchanged.
- Strategy record: `strategies/crypto-intraday-trend-pullback.yaml` (`status: rejected`), note
  [[Crypto Intraday Trend Pullback]]; backtest report [[2026-11-28 Crypto Intraday Trend Pullback holdout]].

## Related
[[2026-11-28 Crypto strategies round 2, survivorship-free]] · [[2026-11-28 Crypto strategy lab]] ·
[[2026-11-28 Crypto pump and dump study]] · [[Crypto Trend Donchian v3]] · [[Crypto Crash Rebound]] ·
[[Crypto Capitulation Reversal v2]] · [[Decision Log]] (D-094, D-103)
