---
type: research
status: draft
market: crypto
tags: [research, crypto, strategies, backtest, survivorship, point-in-time, holdout, trend]
source: claude
updated: 2026-11-28
---
# Crypto strategies round 2, survivorship-free (2026-11-28)

Follow-up to [[2026-11-28 Crypto strategy lab]] (D-094). The lead asked for a step back: the A grades came from
today's 40 most traded Binance coins, a list of survivors, and from one window. This round re-tests every live crypto
strategy on coins that were tradeable at the time, delisted ones included, and over the full Binance history.

## Protocol (written before any holdout look)

### Data
- **Bars:** Binance spot klines from the public archive data.binance.vision (no key), every USDT pair in its S3 listing
  of `data/spot/monthly/klines/` (685 coin pairs after dropping stablecoins, fiat, gold tokens, wrapped copies and
  leveraged tokens; delisted pairs such as LUNAUSDT, FTTUSDT, BCCUSDT, VENUSDT, SRMUSDT are in it). November 2026 from
  the public REST klines (live pairs) or the archive's daily files. Daily from 2017-08-17 (BTCUSDT's first day), end
  2026-11-28 exclusive (last bar 2026-11-27, closed). 4h bars only for coins that are ever in the point-in-time top 40.
  Script: `scripts/research/crypto_pit_data.py`; cache `data/cache/binance_vision/`.
- **Spot, not perps.** The archive has spot daily bars from 2017; USDT-M perps start 2019-09. Every coin is tested on
  its spot pair with the batch's perp funding charge (0.01% per 8h), as D-094 did.
- **Relistings and token swaps:** a halt longer than 2 days (daily) or 1 day (4h) splits a pair into separate
  listings, so a reused symbol (LUNAUSDT after May 2022) or a redenomination (COCOS, SUN, BNX) never joins two price
  scales inside one trade. (First written as 7 days; tightened after the sanity check below, before any test.)
- **Bar sanity first** (table below): by year, the share of flat bars (high = low), open = close, zero or missing
  prices, zero volume, and gaps.

### Universes
- **top40 (survivors):** the 40 coins of each strategy's own D-094 batch (today's most traded coins with a perp),
  over the whole archive, no membership rule.
- **Point-in-time (PIT) top 40:** on the first day of each month, the 40 coin pairs with the most quote volume (USDT)
  over the 30 days before it, among pairs with at least 30 daily bars before that day, that traded on one of the
  3 days before it and are not pegged (median absolute daily move at least 0.3%). Known at 00:00 UTC on the 1st from
  bars that closed before it. A strategy may enter a coin only in its member months; a trade runs to its own exit
  (a delisted coin's last bar closes it).

### Seen data and the clean holdout (lead's protocol correction)
The D-094 grades were selected on the D-094 coins over the D-094 window, so that data is **seen**:
- swing batches (Donchian v1 and v2, Pullback, Squeeze, Crash Rebound; and the 4h swing-mode Breakout Retest and
  Elliott Wave 3): the D-094 coins, entries from 2018-01-01 to 2026-11-26;
- the 4h intraday batches (Capitulation Reversal v1 and v2): the D-094 coins, entries from 2024-12-08 to 2026-11-26.

**Holdout (clean)** = PIT trades that are not seen: coins outside the D-094 list (most delisted coins and every coin
that was big once but is not today), and entries before the D-094 window (2017-08 to 2017-12 for daily; 2017-08 to
2024-12-07 for the 4h Capitulation specs). **Design set** = PIT trades that are seen (the D-094 coins in their member
months inside the D-094 window): variants are chosen on it only.

Rules:
1. Each existing strategy gets **one holdout look**, unchanged. Its in-sample side for the gates is its design set.
2. Refinements and new strategies are designed and chosen on the design set (and the survivor top40 view), then get
   **one holdout look** per kept version. The harness refuses a second look at the same file content
   (`data/results/research/crypto_round2/looks.json`); every run is logged in `runs.jsonl`.
3. **Selection rule for a refinement (fixed now, with Rassam's targets relayed by the lead):** on the design set it
   must have at least 100 trades, expectancy at least +0.15R, profit factor at least 1.3 and a positive 2x-cost
   expectancy. A variant whose trades per year fall under half of its parent's is not eligible unless its demo return
   beats the parent's by at least 25% (a high win rate on a setup that almost never fires is no use). Entries keep
   "most confluences, not all" (about two thirds of the items). Among eligible variants the highest demo-account return
   is kept if it beats the parent's design-set demo return by at least 10% (relative), or comes within 10% of it with
   a demo max drawdown at least 3 points smaller; ties then go to grade, then win rate. At most two kept versions per
   family. Budget: about 40 design-set variants in all, each counted.
4. **Holdout verdict (fixed now):** a version is a forward-test candidate if its holdout grade is C or better and its
   holdout demo return is positive. A new version replaces its parent only if its holdout demo return is higher and
   its grade is not lower. A new version that fails gets `status: rejected` with a one-line reason; parents are never
   edited. A strategy that cannot reach C honestly on the holdout is reported as such (keep as D or reject), not
   pushed with more variants.
5. Ranking: demo-account return first (the batch's $10k crypto account under `config/risk.yaml`: 1% risk a trade,
   20% max position, 5% max open risk, crypto bucket 45%, no leverage), then its max drawdown, then grade, then win
   rate, with trades per year beside it. Trades per year = trades / the set's calendar span (holdout, PIT and top40:
   2017-08-17 to 2026-11-27, 9.28 years; design: the D-094 window, 8.9 years for swing and 1.97 years for the 4h
   intraday specs).

### Engine and grading (shared code, unchanged)
Per coin `batch.stock_spec` (crypto costs: 0.1% taker a side, 2 bps slippage BTC/ETH and 10 bps alts, funding
0.01%/8h on both sides; swing caps 126 calendar days, soft exit from 105; intraday 15 and 5) and `engine.run` at 1x
and at 2x costs. Pooled statistics, gates, demo account and the per-year table from `batch.detail`; the grade from
`grade.grade_result` with the coin-clustered robustness test. One difference from the batch, stated: the 2x-cost
gate is measured on the same trades as the result (the batch uses each coin's whole run). `btc()` reads the same
archive BTCUSDT bars (patched loader in the harness; same klines `load_ohlcv` fetches). Harness:
`scripts/research/crypto_round2.py`. Harness check: the `d094` set re-runs each D-094 batch (its coins, window and
per-coin 70/30 split) and must reproduce the official numbers.

## Results
Every number below comes from `data/results/research/crypto_round2/final.json` (`scripts/research/crypto_round2_report.py`
re-reads the cached trades of each look; demo accounts use full-precision prices, see the shared-code bug below).

### Order of work (fixed before the first holdout look)
All design work, for refinements and for the new ideas C1-C3, was finished and frozen before any holdout look, so
no holdout result could steer a design. Then every version (9 parents, 4 new) got its one look in a single pass.
C1, C2 and C3 are single pre-declared tests (their rules come from the research note, written before any data was
run); each gets its look if its design set clears the minimum bar (100 trades, +0.15R, PF 1.3, 2x cost above 0).

### Harness check (reproduces D-094 exactly)
The `d094` set (same 40 coins, same window, per-coin 70/30 split) on the archive bars gives the official D-094
numbers: Donchian v2 160 trades +0.992R PF 3.08 DD -16.3% demo +47.77% A 88.7; Donchian v1 228 +0.656R demo
+41.34% A 84.4; Pullback 152 +0.741R +67.43% A 84.9; Squeeze 94 +1.20R +77.56% C; Crash Rebound 39 +0.124R -3.17% D;
Capitulation v1 26 +0.372R +7.83% D; Capitulation v2 32 +0.138R +2.25% D (pooled DD -1.0% against -0.8%: a tie in
exit order). The grade score of the two 4h specs differs a little (75.5 / 64.7 against 67.7 / 67.5) because this
harness measures the 2x-cost gate on the out-of-sample trades, the batch on each coin's whole run.

### Data sanity (PIT member coins; share of bars by year)
Daily: flat bars (high = low) at most 0.02% (2018), zero or missing prices 0, zero volume at most 0.03% (2019),
open = close 0.15-1.5% (tick size on low-priced coins). 4h: flat at most 0.02%, zero prices 0, zero volume at most
0.02%, open = close up to 4.0% in 2026 (PEPE, SHIB and other sub-cent coins move in ticks), gaps over 4h 55-117 a
year in 2018-2020 (exchange maintenance). Price jumps over 5x or under 0.2x in one bar: 14, of which 5 are token
swaps or relistings across a 4-18 day halt (COCOS x1295, SUN x0.001, BNX x0.009, STRAX x0.10, LUNAUSDT 2022-05-31);
those split the listing (a halt over 2 days on daily bars, over 1 day on 4h). The rest are real (LUNA, OM, DEXE
crashes; HIFI, UNFI squeezes). Tokenized stocks (B-suffixed pairs listed from June 2026: NVDAB, MSTRB, SNDKB and about
100 more) are not coins and are left out.

### Universe facts
360 coins were ever in the PIT top 40 (2017-10 to 2026-11); 86 of them stopped trading before 2026-11-20 (delisted or
renamed); 37 of the 40 D-094 coins were ever members (CFG, HAEDAL, LISTA never were). Binance had few USDT pairs at
first: 2 eligible coins in late 2017, 5-18 in 2018, 40 from 2019-06. D-094 coins fill 30-35% of member slots in
2019-2022 and 57-62% in 2025-2026, so the holdout is mostly 2018-2023 and coins that are no longer big.

### Design-set results (seen data, before any holdout look)
Design set = the D-094 coins in the months they were PIT members, inside the D-094 window. All seen data.

| Version | Trades | Per year | Win % | Exp R | PF | 2x cost R | Demo | Demo DD | Avg win | Trades at target |
|---|---|---|---|---|---|---|---|---|---|---|
| Donchian v1 | 525 | 59.0 | 37.3 | +0.61 | 2.34 | +0.53 | +345.6% | -15.6% | +47.1% | 22.5% |
| Donchian v2 | 402 | 45.2 | 37.1 | +0.71 | 2.53 | +0.62 | +219.7% | -14.7% | +51.4% | 22.1% |
| Pullback | 387 | 43.5 | 35.4 | +0.52 | 2.14 | +0.43 | +214.4% | -17.7% | +46.4% | 23.0% |
| Squeeze Breakout | 278 | 31.2 | 36.0 | +0.68 | 2.33 | +0.59 | +193.0% | -16.5% | +49.3% | 23.0% |
| Crash Rebound | 157 | 17.6 | 61.8 | +0.23 | 1.79 | +0.19 | +9.0% | -13.0% | +17.5% | 40.8% |
| Capitulation v1 (4h) | 112 | 56.9 | 60.7 | +0.07 | 1.22 | +0.01 | +6.7% | -5.0% | +7.0% | 42.9% (3%) |
| Capitulation v2 (4h) | 213 | 108.2 | 76.1 | +0.25 | 4.01 | +0.23 | +15.9% | -3.1% | +8.7% | 60.1% (3%) |
| Breakout Retest Discount (4h) | 4479 | 503.1 | 34.7 | -0.25 | 0.69 | -0.51 | -66.8% | -75.1% | +11.1% | 15.9% |
| Elliott Wave 3 (4h) | 1446 | 162.4 | 47.2 | +0.05 | 1.10 | -0.01 | +14.4% | -47.9% | +10.8% | 42.7% |
| **new** Donchian v3 | 510 | 57.3 | 26.5 | +0.92 | 2.31 | +0.81 | +450.1% | -19.9% | +50.3% | 16.5% |
| **new** Donchian v4 (C3 funding) | 351 | 39.4 | 39.0 | +0.68 | 2.48 | +0.59 | +251.3% | -13.9% | +48.7% | 23.9% |
| **new** Trend Ensemble (C2) | 191 | 21.5 | 31.4 | +1.29 | 2.85 | +1.12 | +272.8% | -11.3% | +111.8% | 28.3% |
| **new** Cross-Sectional Momentum (C1) | 183 | 20.6 | 43.2 | +0.19 | 1.53 | +0.16 | +39.4% | -10.9% | +27.6% | 28.4% |

"Trades at target" = share of trades netting at least +10% (swing) or +3% (the 4h intraday specs), Rassam's minimum.
Demo = the $10k account over the whole design window (8.9 years swing, 2 years for the 4h intraday specs). Demo
figures in this section use full-precision prices: they were re-evaluated on the same trades after the demo-rounding
bug was found (see below); the first pass, with the batch's rounded prices, picked the same variant.

**Variants (design set only, 12 counted, budget 40):**

| Variant | Change | Trades | Per year | Win % | Exp R | Demo | Demo DD |
|---|---|---|---|---|---|---|---|
| dv2_exit20 | Donchian v2, exit on the prior 20-day low | 338 | 38.0 | 33.4 | +1.03 | +148.1% | -16.8% |
| dv2_stop2atr | 2 ATR stop | 445 | 50.0 | 31.7 | +0.88 | +398.9% | -17.7% |
| dv2_stop1.5atr | 1.5 ATR stop | 488 | 54.8 | 26.8 | +0.99 | +448.7% | -20.6% |
| dv2_btcexit | exit also when BTC closes under its 200-day | 427 | 48.0 | 35.8 | +0.65 | +238.4% | -13.4% |
| dv2_btc50 | BTC filter 50-day above 200-day average | 307 | 34.5 | 38.1 | +0.76 | +183.4% | -16.9% |
| dv2_trail | 4 ATR trail after 2R, 20-day-low exit | 381 | 42.8 | 38.6 | +0.65 | +255.9% | -18.6% |
| dv2_s2_btcexit | 2 ATR stop + BTC exit | 468 | 52.6 | 31.0 | +0.81 | +397.7% | -15.9% |
| **dv2_s15_btcexit** (kept as Donchian v3) | 1.5 ATR stop + BTC exit | 510 | 57.3 | 26.5 | +0.92 | +450.1% | -19.9% |
| pb_btcexit | Pullback + BTC exit | 402 | 45.2 | 35.1 | +0.46 | +191.7% | -15.7% |
| sq_s15_btcexit | Squeeze + 1.5 ATR stop + BTC exit | 305 | 34.3 | 28.9 | +0.92 | +177.7% | -20.9% |
| cr_exit50 | Crash Rebound, exit at the 50-day average | 157 | 17.6 | 54.1 | +0.20 | +5.0% | -13.5% |
| cr_drop15 | Crash Rebound, 7-day drop -15% instead of -20% | 229 | 25.7 | 53.7 | +0.12 | -10.4% | -23.3% |

Donchian v3 is dv2_s15_btcexit written as a file (same rules). C1, C2 and C3 (Donchian v4) are single pre-declared
tests from the research note, not counted as variants: 15 design-set specs in all.

What the selection rule gave: Donchian v3 (dv2_s15_btcexit, demo +450% against the parent's +220%, trades a year up,
win rate down from 37% to 27%). The stop result is a slope, not a peak: 3 ATR +220%, 2 ATR +399%, 1.5 ATR +449%.
Why it works in the account: the risk budget (1% a trade, 5% open) is spent on the stop distance, so a stop half as
far buys a position twice as big and the account holds more coin in the same 5 trades. The cost is visible: win
rate 27% and a 1%-path drawdown of -46.8% (pooled trades in exit order), which fails the 25% gate, so v3 can grade C
at best. No change helped Pullback, Squeeze or Crash Rebound (no new version). Donchian v4 (C3) adds +8% demo with the
rounded prices (under rule 3's 10% bar) and +14% with full prices (over it); either way it gets one look, as the
pre-declared C3 test.

### Verdict in one paragraph
The survivor list flattered every long-trend strategy: on the point-in-time universe (same 2017-2026 window) the
trend set's expectancy falls by a third to two thirds and its demo return roughly halves. On the clean holdout (coins
and years D-094 never saw) only **Donchian v1, Donchian v3 and Crash Rebound reach grade C**; Donchian v2, Squeeze
Breakout and the new Ensemble and funding versions are D, Pullback and the new cross-sectional momentum are F. The
rare-event 4h Capitulation specs, finally tested on the full 1h/4h-era history, lose (-0.14R and -0.02R over 558 and
2,034 holdout trades). The trend edge that is left is real on the full point-in-time universe but is mostly the
2020-2021 bull market, and on the holdout it rests on a handful of coins. Nothing here is proven: these are
candidates for a forward test.

### 1. Clean holdout (the verdict; ranked by demo return)
Unseen coins and years, PIT member months only. In-sample side for the ratio gate = the design set. Demo = the $10k
account over the holdout trades in time order (2017-2026). "Target" = share of trades netting +10% or more (+3% for
the 4h intraday specs).

| Version | Trades | Per year | Win % | Exp R | PF | 1% path DD | 2x cost R | Demo | Demo DD | Avg win | Target | Grade | D-094 grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Donchian v3** (new) | 524 | 56.5 | 21.8 | +0.46 | 1.61 | -62.9% | +0.39 | **+336%** | -47.3% | +66.6% | 14.7% | **C** 57.1 | (new) |
| Donchian v2 | 399 | 43.0 | 29.8 | +0.32 | 1.62 | -36.6% | +0.26 | +117% | -25.8% | +65.9% | 20.8% | D 51.1 | A 88.7 |
| Donchian v4, funding (new) | 353 | 38.0 | 26.6 | +0.32 | 1.61 | -42.9% | +0.27 | +96% | -32.4% | +77.3% | 19.0% | D 50.2 | (new) |
| Squeeze Breakout | 401 | 43.2 | 27.7 | +0.30 | 1.50 | -39.7% | +0.24 | +94% | -25.4% | +73.6% | 20.2% | D 47.0 | C 86.9 |
| **Donchian v1** | 498 | 53.7 | 32.9 | +0.34 | 1.70 | -48.1% | +0.29 | +76% | -32.2% | +59.1% | 23.9% | **C** 53.1 | A 84.4 |
| Trend Ensemble (new, C2) | 177 | 19.1 | 22.6 | +0.56 | 1.73 | -30.1% | +0.48 | +46% | -24.6% | +155.6% | 20.3% | D 66.0 | (new) |
| **Crash Rebound** | 277 | 29.9 | 65.7 | +0.25 | 1.91 | -26.2% | +0.22 | +31% | -16.6% | +17.7% | 45.8% | **C** 78.0 | D 45.0 |
| Pullback | 400 | 43.1 | 29.0 | -0.00 | 1.00 | -43.7% | -0.05 | +13% | -34.7% | +50.3% | 19.2% | F | A 84.9 |
| Cross-Sectional Momentum (new, C1) | 198 | 21.3 | 36.4 | +0.05 | 1.13 | -19.4% | +0.02 | +7% | -19.2% | +37.8% | 24.7% | F 29.1 | (new) |
| Capitulation Reversal v2 (4h) | 2034 | 219.2 | 53.2 | -0.02 | 0.90 | -72.8% | -0.04 | -25% | -37.0% | +9.5% | 42.3% | F | D 67.5 |
| Capitulation Reversal v1 (4h) | 558 | 60.1 | 42.8 | -0.14 | 0.65 | -68.3% | -0.20 | -38% | -43.6% | +7.7% | 31.4% | F | D 67.7 |
| Elliott Wave 3 (4h) | 1942 | 209.3 | 52.1 | +0.01 | 1.03 | -65.7% | -0.03 | -44% | -60.8% | +11.4% | 50.7% | F | (spec) |
| Breakout Retest Discount (4h) | 6217 | 670.0 | 35.2 | -0.18 | 0.76 | -103.5% | -0.38 | -52% | -79.3% | +14.5% | 20.9% | F | (no batch) |

Failed gates: v1 drawdown only; v3 drawdown only; Crash Rebound drawdown only (26.2% against 25%); v2, v4, Squeeze,
Ensemble drawdown and holdout/design ratio; the rest fail most gates. Breakout Retest's -103% path comes from
`stop_gap` trades of -106R to -168R (its stop can sit 0.1 ATR from the swing low, so a gap costs a hundred stops).

### 2. Point-in-time top 40, 2017-2026 (unbiased universe, partly seen data)
| Version | Trades | Per year | Win % | Exp R | PF | Demo | Demo DD | Grade |
|---|---|---|---|---|---|---|---|---|
| Donchian v3 | 1034 | 111.4 | 24.1 | +0.68 | 1.94 | +444% | -28.5% | C 73.6 |
| Squeeze Breakout | 679 | 73.2 | 31.1 | +0.45 | 1.81 | +330% | -17.1% | C 66.4 |
| Donchian v1 | 1023 | 110.3 | 35.2 | +0.48 | 2.02 | +292% | -22.5% | C 76.6 |
| Donchian v4 | 704 | 75.9 | 32.8 | +0.50 | 2.01 | +285% | -20.8% | C 75.6 |
| Trend Ensemble | 368 | 39.7 | 27.2 | +0.94 | 2.29 | +254% | -9.6% | C 79.3 |
| Donchian v2 | 801 | 86.3 | 33.5 | +0.51 | 2.06 | +229% | -18.4% | C 75.7 |
| Pullback | 787 | 84.8 | 32.1 | +0.26 | 1.52 | +103% | -24.4% | D 48.4 |
| Cross-Sectional Momentum | 381 | 41.1 | 39.6 | +0.12 | 1.31 | +28% | -19.4% | D 49.2 |
| Crash Rebound | 434 | 46.8 | 64.3 | +0.24 | 1.86 | +7% | -20.5% | C 73.0 |
| Capitulation v2 (4h) | 2247 | 242.2 | 55.4 | +0.00 | 1.02 | -23% | -37.0% | F |
| Elliott Wave 3 (4h) | 3388 | 365.1 | 50.0 | +0.03 | 1.06 | -29% | -65.9% | F |
| Capitulation v1 (4h) | 670 | 72.2 | 45.8 | -0.11 | 0.73 | -37% | -43.6% | F |
| Breakout Retest Discount (4h) | 10696 | 1152.8 | 35.0 | -0.21 | 0.73 | -59% | -76.1% | F |

Why both tables: the holdout is clean but tilted against longs in later years (it is the coins that are not in
today's top 40, so in 2023-2026 it is mostly coins that faded: survivorship turned around). The PIT set is unbiased
about which coins exist but half of it is the seen D-094 data. The truth for a live trend book sits between them.

### 3. Survivorship effect (same coins' strategy, same 2017-2026 window: survivors vs point-in-time)
| Version | Top40 trades | Top40 exp R | Top40 PF | Top40 demo | PIT trades | PIT exp R | PIT PF | PIT demo | Exp change |
|---|---|---|---|---|---|---|---|---|---|
| Donchian v1 | 737 | +0.78 | 2.70 | +571% | 1023 | +0.48 | 2.02 | +292% | -0.30R |
| Donchian v2 | 561 | +0.95 | 3.05 | +466% | 801 | +0.51 | 2.06 | +229% | -0.44R |
| Donchian v3 | 721 | +1.10 | 2.56 | +727% | 1034 | +0.68 | 1.94 | +444% | -0.42R |
| Donchian v4 | 483 | +0.99 | 3.15 | +457% | 704 | +0.50 | 2.01 | +285% | -0.49R |
| Pullback | 539 | +0.74 | 2.68 | +377% | 787 | +0.26 | 1.52 | +103% | -0.48R |
| Squeeze Breakout | 403 | +1.03 | 3.08 | +361% | 679 | +0.45 | 1.81 | +330% | -0.58R |
| Trend Ensemble | 274 | +2.42 | 4.48 | +381% | 368 | +0.94 | 2.29 | +254% | -1.48R |
| Crash Rebound | 225 | +0.22 | 1.77 | +6% | 434 | +0.24 | 1.86 | +7% | +0.02R |
| Capitulation v1 (4h) | 424 | -0.08 | 0.79 | -20% | 670 | -0.11 | 0.73 | -37% | -0.03R |
| Capitulation v2 (4h) | 1092 | +0.05 | 1.27 | -12% | 2247 | +0.00 | 1.02 | -23% | -0.05R |

The effect is a trend-following effect: a list of today's winners applied to the past keeps the coins whose trends
paid. The mean-reversion specs barely move. (Cross-sectional momentum has no top40 view: `xrank` ranks only within
PIT members.)

### 4. By year (expectancy R / demo-account return that calendar year)
| Version | Set | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|
| Donchian v1 | holdout | -0.49 / -1% | -0.18 / -6% | +1.50 / +60% | +0.95 / +68% | -0.71 / -18% | +0.07 / -2% | -0.22 / +1% | -0.41 / -8% | -0.40 / -6% |
| Donchian v1 | PIT | -0.59 / -8% | +0.14 / +6% | +1.88 / +56% | +0.94 / +178% | -0.72 / -20% | +0.48 / +4% | +0.24 / +22% | -0.32 / -7% | +0.07 / -2% |
| Donchian v2 | holdout | | -0.39 / -7% | +1.23 / +83% | +0.86 / +66% | no trades | -0.09 / -7% | -0.27 / -8% | -0.43 / -8% | -0.50 / -3% |
| Donchian v2 | PIT | | -0.21 / -2% | +1.62 / +75% | +0.84 / +101% | no trades | +0.33 / -14% | +0.18 / +12% | -0.33 / -6% | +0.38 / +4% |
| Donchian v3 | holdout | | -0.38 / -5% | +2.05 / +180% | +0.55 / +192% | no trades | -0.30 / -23% | -0.26 / -14% | -0.54 / -12% | -0.60 / -4% |
| Donchian v3 | PIT | | -0.21 / -4% | +2.37 / +48% | +0.47 / +243% | no trades | +0.40 / -16% | +0.36 / +22% | -0.37 / +3% | +0.71 / +6% |
| Squeeze | holdout | | -0.48 / -14% | +0.69 / +43% | +1.95 / +101% | no trades | -0.20 / -12% | -0.17 / -4% | -0.29 / -3% | -0.48 / -4% |
| Crash Rebound | holdout | -1.02 / -10% | -0.16 / -4% | +0.15 / +2% | +0.45 / +15% | +0.53 / +8% | +0.69 / +6% | +0.58 / +13% | -0.07 / 0% | -0.14 / -1% |
| Capitulation v1 | holdout | -0.53 / -7% | -0.45 / -13% | -0.12 / -3% | -0.18 / -5% | -0.42 / -16% | -0.20 / -6% | +0.24 / +3% | +0.09 / 0% | +0.01 / +1% |
| Capitulation v2 | holdout | -0.10 / -10% | +0.07 / +2% | -0.20 / -10% | +0.03 / -9% | -0.20 / -13% | +0.14 / +3% | +0.11 / -1% | +0.23 / +9% | +0.14 / +2% |

The BTC 200-day filter keeps v2/v3/Squeeze out of 2022 entirely (v1, without it, lost -0.72R that year). Outside
2020-2021 the trend set is about flat to negative on the holdout. Crash Rebound is the only spec positive in 2022.
Capitulation v1 was positive only in 2024-2026, about the window D-094 designed it on; v2 is near zero in every year.

### 5. Robustness, the one-bet question, and the drawdown halt
| Version | Set | Exp R | 5th pct (coins resampled) | Without best coins | Without best 5 trades | 15% halt first hit |
|---|---|---|---|---|---|---|
| Donchian v1 | PIT / holdout | +0.48 / +0.34 | +0.31 / +0.08 | +0.22 (8) / -0.03 (7) | +0.30 / +0.05 | 2022-09 / 2022-10 |
| Donchian v2 | PIT / holdout | +0.51 / +0.31 | +0.31 / +0.03 | +0.20 (8) / -0.07 (6) | +0.30 / -0.02 | 2023-08 / 2023-08 |
| Donchian v3 | PIT / holdout | +0.68 / +0.46 | +0.38 / -0.01 | +0.23 (8) / -0.16 (6) | +0.37 / -0.08 | 2020-05 / 2020-06 |
| Squeeze | PIT / holdout | +0.45 / +0.30 | +0.25 / +0.03 | +0.10 (9) / -0.10 (7) | +0.24 / -0.03 | 2020-05 / 2019-11 |
| Ensemble | PIT / holdout | +0.94 / +0.56 | +0.48 / +0.06 | +0.42 (5) / +0.02 (4) | +0.41 / -0.12 | never / 2025-01 |
| Crash Rebound | PIT / holdout | +0.24 / +0.25 | +0.17 / +0.16 | +0.19 (7) / +0.17 (6) | +0.21 / +0.21 | 2018-11 / 2019-09 |

`config/risk.yaml` says pause the account at a 15% drawdown from the peak; every account here would have hit it
(the demo reports it, it does not apply it). Overlap with Donchian v2 (share of a version's PIT trades that start
inside a v2 trade on the same coin): v4 99.4%, v3 98.5%, Ensemble 92.9%, Pullback 86.1%, Cross-Sectional
Momentum 77.7%, Squeeze 60.4%, v1 57.8% (v1 trades twice as often), Elliott 26.9%, Breakout Retest 17.1%,
Capitulation v2 10.9%, Capitulation v1 7.0%, Crash Rebound 0.9%. The trend set and the new C1/C2/C3 are one bet. Crash Rebound
is the only different one, and it is small (+0.25R, 30 trades a year, average win +17.7%).

## Decisions under the pre-declared rules
- **Forward-test candidates (holdout C or better, holdout demo positive):** Donchian v3, Donchian v1, Crash Rebound.
- **Donchian v3 replaces v2** (rule 4: holdout demo +336% against +117%, grade C against D). Caveat that decides how
  to use it: its demo drawdown is about double v2's (-47% holdout, -28.5% PIT); it buys its return with exposure.
- **No new versions** of Pullback, Squeeze, Crash Rebound or the Capitulation specs (no variant passed rule 3).
- **Rejected (files created here, one line each):** Donchian v4 (funding filter, D, no gain over v2), Trend Ensemble
  (D), Cross-Sectional Momentum (F).
- **Recommended to the lead (files not created here, left unchanged):** reject Pullback (holdout -0.00R, 86% inside
  v2 trades), Capitulation Reversal v1 and v2 (lose over 2018-2026), Breakout Retest Discount and Elliott Wave 3
  (F on every set). Squeeze and Donchian v2 are D on the holdout: keep as D or retire in favour of v3/v1.
- Rassam's targets: grade C reached honestly by 3 of 13; win rate is 22-33% for every trend version (Crash Rebound
  66%); no strategy was stacked with confluences to raise it. Trades a year stay at 19-57 on the holdout.

## Official batch for the kept version (seen data, for the app's grade list)
`edgewise batch strategies/crypto-trend-donchian-v3.yaml --universe binance_top --mode swing --filter none
--start 2018-01-01 --end 2026-11-27`, job `6839e639be75`: 187 OOS trades, +1.24R, PF 2.83, win 27.8%, pooled DD
-28.0% (gate fails), 2x cost +1.00R, demo +79.5% (v2: +47.8%), demo DD -14.3%, grade C 81.6. This is the D-094
survivor list and window, so it is not evidence; it only puts v3 in the app's grades. Report:
[[2026-11-28 Crypto Trend Donchian v3 BINANCE Binance top 40 swing]].

## Shared-code bug found (not fixed here; batch.py belongs to the batch owner)
`batch.trade_records` rounds `entry`, `exit` and `stop` to 4 decimals (`_num(..., 4)`), and `batch.demo_account`
sizes from those rounded prices. A coin under $0.00005 (PEPE, SHIB, BTT, WIN, BONK, ...) gets entry = stop = 0 and is
silently dropped from the demo account (or, if one side rounds to 0, raises ZeroDivisionError: it crashed the first
Breakout Retest look); coins between $0.00005 and about $0.01 are mis-sized. D-094 Donchian v2's demo +47.77% drops 2
PEPE trades; with full prices it is +45.64%. This harness keeps full prices for the demo (every demo figure above).
Fix: keep full precision (or relative precision) for prices in `trade_records`.

## Count of tests
- Design-set variants: 12 (budget 40), plus 3 pre-declared single tests (C1, C2, C3) and the 9 unchanged parents.
  Every design run is in `data/results/research/crypto_round2/runs.jsonl`; the variants were re-evaluated once after
  the demo-rounding fix (same trades, same choice).
- Holdout looks: 13, one per version (`looks.json`); none repeated. Breakout Retest's first attempt crashed in the
  demo account before any result was computed or seen, and ran once after the fix.
- One official batch (v3, seen data).

## What could not be run, and caveats
- Perp bars were not used: every coin trades on its spot pair with the flat 0.01%/8h funding charge (real funding
  averaged 0.0106%/8h on BTC 2020-2026, but runs to 0.75-1.1% a day on shorts after pumps, D-094). Coins that only
  ever had a perp (no spot pair) are not in the universe.
- Funding history from the archive starts 2020-01 (2019-09 to 2019-12 is missing); v4's filter needs 180 days anyway.
- Binance had few USDT pairs in 2017-2018 (2-18 eligible coins), so 2018 rows are thin.
- The PIT ranking uses spot quote volume on Binance only, not market cap or other venues.
- A delisted coin's last bar closes its trade at that bar's close; a real delisting can gap below it.
- Slippage is the batch's 10 bps for alts at every size; v3's tighter stops make it more sensitive to stop slippage.
- The demo account ignores the 15% drawdown halt (reported above) and the daily-loss stop.
- `xrank` and `funding` are new DSL functions (causality tests in `tests/test_xrank_funding.py`); they are not yet
  wired into any bot's knowledge (`make map` not run: no agent, workflow or tool file was changed).

## Files
- Data and universe: `scripts/research/crypto_pit_data.py` (cache `data/cache/binance_vision/`).
- Harness: `scripts/research/crypto_round2.py`; variants: `scripts/research/crypto_round2_variants.py` (specs in
  `scripts/research/crypto_round2_specs/`); final tables: `scripts/research/crypto_round2_report.py`
  (`data/results/research/crypto_round2/final.json`).
- New strategies: [[Crypto Trend Donchian v3]], [[Crypto Trend Donchian v4]] (rejected), [[Crypto Trend Ensemble]]
  (rejected), [[Crypto Cross-Sectional Momentum]] (rejected).
- Backtest report: [[2026-11-28 Crypto round 2 point-in-time holdout]].

## Related
[[2026-11-28 Crypto strategy lab]] · [[2026-11-28 Crypto pump and dump study]] · [[2026-11-28 New strategy research]] ·
[[Crypto Trend Donchian v2]] · [[Crypto Crash Rebound]] · [[Decision Log]] (D-094)
