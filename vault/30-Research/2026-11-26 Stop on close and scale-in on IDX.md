---
type: research
status: draft
market: idx
tags: [research, idx, execution, stops]
source: claude
updated: 2026-11-26
---
# Stop on a close or on a touch, and scale-in, on IDX (2026-11-26)

Two execution questions taken from the Indonesian research desks' trade plans ([[Scale-In and Stop on Close]]): is a
stop that acts on a close below the level better than one that acts on a touch, and does buying in three steps down
beat one entry? Event study on daily bars. Code: `scripts/research/idx_stop_and_scalein.py`. A null result counts.

## Verdict
- **Close stop against touch stop, PULLBACK entries (buy near support in an uptrend): the close stop is worse.** Mean
  -0.72 pp per trade in sample (n = 600, 95% interval -1.18 to -0.15) and -1.20 pp out of sample (n = 307, interval
  -2.79 to +0.37, so out of sample alone it is not proven). The two rules gave a different result in 80% of trades.
- **It hurts most when breadth is weak.** Breadth below 35%: -0.87 pp in sample (n = 362), -3.81 pp out of sample
  (n = 99, interval -5.14 to -2.00). With breadth above 50% the difference is zero within noise (n = 68 and 104).
- **BREAKOUT entries (new 60-day closing high above the 200-day average): the two stops cannot be told apart.**
  -0.09 pp in sample (n = 669), +0.22 pp out of sample (n = 350), median 0, intervals straddle zero. The stop sits a
  median 21.5% below the entry, so a dip under it is rare and the rule matters little.
- **The tail is where the close stop costs.** PULLBACK stopped trades, 99th percentile loss: 23.5% against 15.3% in
  sample, 31.8% against 16.0% out of sample (worst 42.4% against 31.6%). A close stop exits a day later and the gap
  is its price. On BREAKOUT the tails are the same (about 50% to 61% either way).
- **Scale-in does not beat a single entry on the capital intended.** In the 2%/4% variant (n = 621) it looks better on
  deployed capital in all 4 cells (2 rules x 2 samples) and worse on the full 3 units in all 4 (touch stop, all data: -0.73%
  against +0.10%). The declared 4%/8% design passes its own gate on only 46 of 907 pullbacks: too few to conclude.
- Neither stop is shown to add an edge over holding: with a touch stop PULLBACK beats no stop by 1.4 pp in sample
  but 0.2 pp out of sample (n = 600, 307).

## What was measured
- **Data:** the Brief's cached exchange panel (`stock.context()`): 982 IDX tickers, 1,202 sessions, 2021-11-23 to
  2026-11-25, split-adjusted open, high, low, close. This is not the 2018 Yahoo panel of [[2026-11-26 Why known setups fail on IDX]];
  the history is shorter. Universe each day: the Brief's liquidity mask (median 20-session traded value at least
  Rp10 billion, price at least Rp100), 88 to 95 stocks a day.
- **Split by time:** in sample = first 70% of sessions (2021-11-23 to 2025-05-28); out of sample = the last 30% (from
  2025-06-02). A trade belongs to the sample of its entry day. Parameters were fixed before any result was seen.
  The out-of-sample window was looked at once.
- **Signals** (close of day t, entry at the open of t+1, one open trade per stock and signal, locked for 60 sessions
  so every exit rule has the same entries):
  - BREAKOUT: close is the highest close of 60 sessions and above the 200-session average (100 sessions when the
    stock has fewer than 200; 16.9% of entries used 100).
  - PULLBACK: close above the 200-session average, within 5% above the lowest low of 20 sessions, 50-session average
    above its value 20 sessions ago.
- **Stop level L**, fixed at entry: lowest low of 20 sessions up to day t minus 0.5 x ATR(14) (simple mean of true
  range). Median distance from entry: BREAKOUT 21.5%, PULLBACK 5.7%.
- **Exits, same entries and same L:** TOUCH stop (exits at L when the low reaches it, at the open if the session opens
  below it); CLOSE stop (a close below L exits at the next open); NO stop. All exit at the close of session entry+60.
  Variant (declared): a target at entry + 2 x (entry - L), filled when the high reaches it; stop first in a tie (a
  close stop cannot act before the close, so the target fills first).
- **Scale-in** (PULLBACK only): 3 units at once against 1 unit at the open plus bids at 4% and 8% below the first fill,
  filled from the next session on and only before an exit; the same L for all; skip if L is not at least 10% below the
  first fill. Variant (declared before running, because the gate was foreseen to bind): bids at 2% and 4%, gate 5%.
- **Costs:** 0.6% per round trip (0.40% fees + 2 x 10 bps slippage), charged on every tranche.
- **Dropped:** 378 signals whose 60-session window was not complete (the latest sessions), 225 whose entry open is not
  known (the Brief's `open_known` flag; the open is then a stand-in). A close-stop exit at an unknown open uses the stand-in.
- **Breadth:** share of all 982 tickers above their own 50-day average at the decision close ([[Market Breadth]]),
  not junk-filtered here.
- **Bootstrap:** 2,000 resamples of entry months (54 months) with replacement, seed 7; trades in one month are not independent.
- **Not modelled:** tick size, and the lower daily price limit. A stock can lock at its lower limit and no stop fills.
  That flatters both stops and the close stop more, because it has to wait a day for its exit while the stock keeps
  falling. Also not modelled: position sizing by stop distance, dividends, trades overlapping across stocks, and
  whether delisted tickers are in the panel (not checked).

## Tables
Net of costs. Benchmark = equal-weight liquid universe, open of the entry day to the close 60 sessions later, net of
0.6%, over the same entry days. It is a 60-session hold, so it is the right comparison for NO stop only.

### 1. Per signal and exit rule
| signal | sample | rule | n | mean % | median % | win % | stopped % | avg loss stopped % | avg hold | bench % |
|---|---|---|---|---|---|---|---|---|---|---|
| BREAKOUT | IS | touch | 669 | -2.38 | -8.10 | 33 | 37 | -19.76 | 48.1 | -3.27 |
| BREAKOUT | IS | close | 669 | -2.47 | -7.18 | 33 | 32 | -20.95 | 50.2 | -3.27 |
| BREAKOUT | IS | none | 669 | -2.55 | -6.16 | 35 | 0 | - | 60.0 | -3.27 |
| BREAKOUT | OOS | touch | 350 | +2.30 | -10.60 | 34 | 39 | -26.93 | 48.3 | -2.33 |
| BREAKOUT | OOS | close | 350 | +2.53 | -9.43 | 36 | 33 | -29.89 | 51.7 | -2.33 |
| BREAKOUT | OOS | none | 350 | +1.99 | -7.92 | 37 | 0 | - | 60.0 | -2.33 |
| PULLBACK | IS | touch | 600 | -0.12 | -5.72 | 18 | 80 | -6.33 | 22.2 | -3.38 |
| PULLBACK | IS | close | 600 | -0.84 | -6.69 | 22 | 74 | -8.63 | 27.4 | -3.38 |
| PULLBACK | IS | none | 600 | -1.53 | -5.93 | 36 | 0 | - | 60.0 | -3.38 |
| PULLBACK | OOS | touch | 307 | +1.79 | -6.30 | 15 | 84 | -7.09 | 18.2 | +1.35 |
| PULLBACK | OOS | close | 307 | +0.59 | -8.34 | 21 | 79 | -10.27 | 23.8 | +1.35 |
| PULLBACK | OOS | none | 307 | +1.61 | -5.60 | 39 | 0 | - | 60.0 | +1.35 |

Variant with a 2R target:

| signal | sample | rule | n | mean % | median % | win % | stopped % | avg loss stopped % | avg hold | bench % |
|---|---|---|---|---|---|---|---|---|---|---|
| BREAKOUT | IS | touch | 669 | -2.99 | -7.74 | 34 | 36 | -19.83 | 44.3 | -3.27 |
| BREAKOUT | IS | close | 669 | -3.01 | -6.85 | 34 | 31 | -21.01 | 46.4 | -3.27 |
| BREAKOUT | IS | none | 669 | -3.16 | -5.68 | 36 | 0 | - | 56.1 | -3.27 |
| BREAKOUT | OOS | touch | 350 | +1.09 | -9.93 | 37 | 38 | -26.96 | 41.1 | -2.33 |
| BREAKOUT | OOS | close | 350 | +1.45 | -8.57 | 39 | 31 | -30.04 | 44.3 | -2.33 |
| BREAKOUT | OOS | none | 350 | +0.84 | -7.05 | 40 | 0 | - | 52.4 | -2.33 |
| PULLBACK | IS | touch | 600 | -0.85 | -4.96 | 33 | 66 | -6.29 | 11.0 | -3.38 |
| PULLBACK | IS | close | 600 | -1.31 | -5.48 | 38 | 57 | -8.80 | 14.0 | -3.38 |
| PULLBACK | IS | none | 600 | -1.99 | +2.34 | 54 | 0 | - | 37.4 | -3.38 |
| PULLBACK | OOS | touch | 307 | -0.43 | -5.50 | 32 | 67 | -7.00 | 6.9 | +1.35 |
| PULLBACK | OOS | close | 307 | -0.38 | -4.52 | 42 | 51 | -10.86 | 9.3 | +1.35 |
| PULLBACK | OOS | none | 307 | +0.95 | +7.67 | 61 | 0 | - | 29.8 | +1.35 |

### 2. Close minus touch, per trade (percentage points)
| signal | sample | n | mean pp | median pp | 95% CI (month-clustered) | share differ % |
|---|---|---|---|---|---|---|
| BREAKOUT | IS | 669 | -0.09 | +0.00 | -0.41 .. +0.29 | 37 |
| BREAKOUT | OOS | 350 | +0.22 | +0.00 | -0.44 .. +0.81 | 39 |
| PULLBACK | IS | 600 | -0.72 | -0.63 | -1.18 .. -0.15 | 80 |
| PULLBACK | OOS | 307 | -1.20 | -1.12 | -2.79 .. +0.37 | 84 |

Variant with a 2R target:

| signal | sample | n | mean pp | median pp | 95% CI (month-clustered) | share differ % |
|---|---|---|---|---|---|---|
| BREAKOUT | IS | 669 | -0.03 | +0.00 | -0.39 .. +0.44 | 36 |
| BREAKOUT | OOS | 350 | +0.36 | +0.00 | -0.32 .. +0.94 | 37 |
| PULLBACK | IS | 600 | -0.46 | -0.02 | -0.80 .. -0.13 | 64 |
| PULLBACK | OOS | 307 | +0.04 | +0.00 | -1.16 .. +1.02 | 62 |

### 3. Close minus touch by breadth at entry
| signal | sample | breadth | n | mean pp | 95% CI | share differ % | touch mean % | close mean % |
|---|---|---|---|---|---|---|---|---|
| BREAKOUT | IS | >50% | 132 | -0.35 | -0.54 .. -0.14 | 34 | +2.47 | +2.12 |
| BREAKOUT | IS | 35-50% | 225 | -0.26 | -0.66 .. +0.15 | 36 | -4.79 | -5.05 |
| BREAKOUT | IS | <35% | 312 | +0.15 | -0.48 .. +0.90 | 39 | -2.70 | -2.55 |
| BREAKOUT | OOS | >50% | 195 | -0.02 | -1.10 .. +0.86 | 40 | +0.28 | +0.25 |
| BREAKOUT | OOS | 35-50% | 118 | +0.43 | -0.51 .. +1.07 | 35 | +10.32 | +10.74 |
| BREAKOUT | OOS | <35% | 37 | +0.89 | -0.46 .. +3.12 | 43 | -12.57 | -11.68 |
| PULLBACK | IS | >50% | 68 | -0.05 | -1.14 .. +3.68 | 76 | +0.93 | +0.88 |
| PULLBACK | IS | 35-50% | 170 | -0.68 | -1.59 .. +0.70 | 82 | +1.12 | +0.44 |
| PULLBACK | IS | <35% | 362 | -0.87 | -1.39 .. -0.33 | 80 | -0.89 | -1.76 |
| PULLBACK | OOS | >50% | 104 | +0.34 | -2.83 .. +2.57 | 84 | +1.62 | +1.97 |
| PULLBACK | OOS | 35-50% | 104 | -0.26 | -1.95 .. +0.59 | 72 | +9.42 | +9.16 |
| PULLBACK | OOS | <35% | 99 | -3.81 | -5.14 .. -2.00 | 96 | -6.04 | -9.86 |

### 4. Tail: realised loss of stopped trades (loss in %, so larger is worse)
| signal | sample | rule | n stopped | median | p90 | p99 | worst |
|---|---|---|---|---|---|---|---|
| BREAKOUT | IS | touch | 250 | 17.1 | 34.4 | 49.6 | 67.7 |
| BREAKOUT | IS | close | 216 | 17.7 | 36.8 | 49.5 | 54.5 |
| BREAKOUT | OOS | touch | 137 | 24.2 | 49.9 | 61.6 | 69.6 |
| BREAKOUT | OOS | close | 114 | 27.6 | 50.5 | 60.7 | 68.8 |
| PULLBACK | IS | touch | 480 | 6.2 | 9.1 | 15.3 | 18.0 |
| PULLBACK | IS | close | 446 | 7.7 | 13.5 | 23.5 | 30.0 |
| PULLBACK | OOS | touch | 257 | 6.8 | 10.7 | 16.0 | 31.6 |
| PULLBACK | OOS | close | 241 | 9.3 | 17.0 | 31.8 | 42.4 |

### 5. Scale-in against single entry (PULLBACK; "deployed" = return on capital actually filled, "intended" = on all 3 units)
Declared design, 4% and 8% bids, gate 10%:

| sample | rule | plan | n | mean % deployed | mean % intended (3 units) | T2 filled % | T3 filled % | stopped % | avg loss stopped % (deployed) |
|---|---|---|---|---|---|---|---|---|---|
| IS | touch | single | 19 | -12.95 | -12.95 | - | nan | 100 | -12.95 |
| IS | touch | scale | 19 | -9.52 | -8.24 | 84 | 84 | 100 | -9.52 |
| IS | close | single | 19 | -13.15 | -13.15 | - | nan | 95 | -15.01 |
| IS | close | scale | 19 | -9.53 | -8.47 | 89 | 89 | 95 | -11.48 |
| OOS | touch | single | 27 | -6.10 | -6.10 | - | nan | 89 | -13.98 |
| OOS | touch | scale | 27 | -2.47 | -6.44 | 89 | 85 | 89 | -9.98 |
| OOS | close | single | 27 | -9.19 | -9.19 | - | nan | 89 | -17.45 |
| OOS | close | scale | 27 | -5.59 | -9.87 | 93 | 89 | 89 | -13.49 |
| ALL | touch | single | 46 | -8.93 | -8.93 | - | nan | 93 | -13.52 |
| ALL | touch | scale | 46 | -5.38 | -7.18 | 87 | 85 | 93 | -9.78 |
| ALL | close | single | 46 | -10.82 | -10.82 | - | nan | 91 | -16.41 |
| ALL | close | scale | 46 | -7.22 | -9.29 | 91 | 89 | 91 | -12.63 |

Variant, 2% and 4% bids, gate 5%:

| sample | rule | plan | n | mean % deployed | mean % intended (3 units) | T2 filled % | T3 filled % | stopped % | avg loss stopped % (deployed) |
|---|---|---|---|---|---|---|---|---|---|
| IS | touch | single | 394 | -0.87 | -0.87 | - | nan | 78 | -7.58 |
| IS | touch | scale | 394 | +0.89 | -1.48 | 85 | 78 | 78 | -5.63 |
| IS | close | single | 394 | -1.24 | -1.24 | - | nan | 72 | -9.81 |
| IS | close | scale | 394 | +0.63 | -1.92 | 89 | 82 | 72 | -7.73 |
| OOS | touch | single | 227 | +1.79 | +1.79 | - | nan | 81 | -8.58 |
| OOS | touch | scale | 227 | +3.56 | +0.56 | 78 | 74 | 81 | -6.66 |
| OOS | close | single | 227 | +0.32 | +0.32 | - | nan | 75 | -11.88 |
| OOS | close | scale | 227 | +2.23 | -0.93 | 85 | 81 | 75 | -9.81 |
| ALL | touch | single | 621 | +0.10 | +0.10 | - | nan | 79 | -7.95 |
| ALL | touch | scale | 621 | +1.87 | -0.73 | 82 | 76 | 79 | -6.01 |
| ALL | close | single | 621 | -0.67 | -0.67 | - | nan | 73 | -10.59 |
| ALL | close | scale | 621 | +1.22 | -1.56 | 88 | 82 | 73 | -8.51 |

### 6. Sanity
Trades per entry year (the first entry is 2022-04-19, because the 100-session average needs history; the last is
2026-09-02, because later entries have no complete 60-session window):

| signal | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| BREAKOUT | 198 | 184 | 225 | 269 | 143 |
| PULLBACK | 201 | 162 | 199 | 217 | 128 |

stocks above 3% of all 1926 trades: none
top 5 stocks: AKRA 1.1%, MAPI 1.1%, BMRI 1.0%, ISAT 1.0%, MEDC 1.0%; distinct stocks 335
median stop distance (entry-L)/entry: BREAKOUT 21.5%, PULLBACK 5.7%; PULLBACK passing the 10% gate: 46 of 907
months in sample 54; trades with a NaN in the 60-session window are not excluded (stops skip NaN days)

No stock has more than 3% of all 1,926 trades (largest: AKRA, MAPI 1.1%); 335 distinct stocks. No year holds more than
28% of either signal. The declared scale-in gate passes 46 of 907 PULLBACK entries.

## What it does not show
- **Not an edge.** There was no walk-forward, Monte Carlo or forward test, and margins over the benchmark are small and
  uneven (BREAKOUT touch: +0.9 pp in sample, +4.6 pp out of sample; PULLBACK touch: +3.3 and +0.4 pp). BREAKOUT mean returns
  sit far above the medians (touch, in sample: mean -2.38%, median -8.10%) because a few pump-like names return
  +300% or more (JARR, IMPC, CUAN) and a few lose 60% or more (TRUE, PURI, EURO). A 21% median stop is wide:
  position size would have to shrink to keep the loss at the stop inside the limits in `config/risk.yaml`.
- **The out-of-sample window is one regime** (June 2025 to late 2026) and entries span 4.4 years in all. Late in-sample trades have
  60-session windows that run into the out-of-sample period.
- **Pullback stopped trades are 80% of the sample**, so the PULLBACK result is mostly a result about tight stops, not
  about closes. Overlap between stocks in the same month is only handled by the month-clustered interval.
- **The scale-in test is conditional on a fall:** a tranche fills only when price drops, and most of those trades are
  stopped. Idle cash earns 0 here. It says nothing about a plan that sizes tranches by risk or holds without a stop.
- Not tested: stops other than the 20-day low minus 0.5 ATR, exits other than 60 sessions, targets in steps, intraday data.

## What to do with it
- **Do not build `stop_on: close` for tight-stop entries** (PULLBACK, buy near support). It loses 0.7 to 1.2 pp a trade
  and has the fatter tail. If the desk's plan says "stop on a close", the number to plan with is the loss at the
  gap, not at the level.
- **For wide-stop breakout entries it makes no measurable difference**, so there is no reason to build it for them
  either. If it is built at all, build it as a research option only, with the causality test already listed in
  [[Scale-In and Stop on Close]], and re-run this study on any strategy that uses it.
- **Do not add scale-in as an engine feature on this evidence.** If tested later, judge it on the capital intended,
  not deployed, and size every tranche so the whole position at the stop stays inside the risk limit.
- Next measurement if wanted: the same two questions on hourly bars, where a close stop can act within the day.

Related: [[Scale-In and Stop on Close]], [[Market Breadth]], [[2026-11-26 Why known setups fail on IDX]].
