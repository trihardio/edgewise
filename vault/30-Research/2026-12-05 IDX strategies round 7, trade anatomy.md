---
type: research
market: idx
tags: [research, backtest, idx, holdout, stops, entries, exits]
source: claude
updated: 2026-12-05
---
# IDX strategies, round 7: trade anatomy (stops, entries, exits)

Asked by Rassam on 2026-12-05: some winners could have earned more with a smaller stop, a better entry or a higher
take-profit; some losers are early entries and stop hunts; some positions sit in deep drawdown. Improve every strategy,
link strategies where that gives a stronger confluence, step back where needed. He wants a high win rate with profit.
Paper only. Nothing here is a proven edge.

Scope: the seven live IDX daily strategies ([[2026-11-28 IDX strategies round 6, long window]] left them standing).
The IDX hourly set is not re-searched: its 720-day window is spent (D-093). Crypto is in the last section.

## Protocol (written before any variant was run)
- **Data and engine:** as round 6. Yahoo daily bars, All IDX (838 stocks, today's listing), junk filter on, 2009-01-01 to
  2026-11-28, one official engine pass per stock (`scripts/research/idx_round6_harness.py`).
- **Design set:** entries 2018-01-01 to 2026-11-27. All measuring and choosing happens here.
- **Holdout:** entries 2009-01-01 to 2017-12-31. Round 6 looked at it once for each parent, so the parents' holdout
  figures are known. Each new frozen version gets one look. 2015-2017 is the clean part (real open prices) and is
  shown apart.
- **Step 1, anatomy** (`scripts/research/idx_round7_anatomy.py`): the path of every design trade in R of its own
  stop. It describes; it does not choose.
- **Step 2, variants** (`scripts/research/idx_round7_variants.py`), the same 11 for each of the 7 parents (77 runs):

| Family | Rassam's question | Variants |
|---|---|---|
| A smaller stop | "smaller SL" | ATR stop 2.0 and 1.5 (parents: 3.0) |
| B wider stop | "SL hunts" | ATR stop 4.0 |
| C limit entry | "better entries" | `entry.limit` 0.25 and 0.5 of the way to the stop, live 5 sessions |
| D hold entry | "early entries" | enter K sessions after the signal, only if no low went more than d of the stop distance below the signal close: K 3 or 5, d 0.25 or 0.5 |
| E exits | "higher TP", give-back | 2 ATR(22) trail once +3R is reached; stop locked to +1R at +3R and to +3R at +5R |

  Family D was added after step 1 (the anatomy showed the early dip separates winners from losers); the other
  families come straight from Rassam's message. No re-entry after a stop is tested: step 1 shows most stops do not
  come back.
- **Kept on the design set, replacement families (A, B, C, E).** All must hold against the parent P:
  1. demo return ≥ P's;
  2. demo max drawdown ≤ 1.25 × P's;
  3. trades a year ≥ 0.6 × P's and at least 100 design trades;
  4. pooled gates in its own R: expectancy ≥ +0.15R, profit factor ≥ 1.3;
  5. if P passes the two "carried by a few stocks" tests, so does the variant.
  R shrinks with the stop, so R averages are not compared across stop sizes; the demo account is the comparison.
- **Kept on the design set, family D.** A hold entry trades far less by design, so it is judged as a new line beside
  the parent, never as its replacement: at least 100 design trades, win rate ≥ P's + 10 points, expectancy ≥ +0.15R,
  profit factor ≥ 1.3, demo return above 0, demo drawdown ≤ 1.25 × P's, and rule 5. Under 24 trades a year is
  flagged thin.
- **Family G, linked strategies (declared before it was run; `scripts/research/idx_round7_links.py`).** Rassam: "link
  multiple strategies to get a stronger confluence". Screen on the design trades: a trade is linked when another of
  the seven strategies entered the same stock in the 30 days up to its entry, or held it on that day. A link goes to a
  real build only if the linked trades number at least 100, win at least 10 points more often than all of the parent's
  trades and average more R. The build is a rule in the strategy file (the other strategy's whole entry read over the
  last 20 sessions), run through the engine and judged as family D. Also shown: all seven on one demo account.
- **One per parent and family type:** the highest design demo; within 5% (relative) the lower drawdown, then the
  higher win rate. A parent with kept variants in two families gets one combined version, run once and kept only if
  it beats both under the same rules.
- **Family W, win-rate exits (added after the A to E design results, before it was run, no holdout seen).** A smaller
  stop lowers the win rate, and Rassam asked for a high one. Only on a parent whose smaller stop was kept, on top of
  that stop: W1 = sell a third at +1.5R and move the stop to break-even there; W2 = sell half at +2R and move the stop
  to break-even there. A W version is kept beside the smaller-stop version (Rassam picks) only if its design demo ≥ the
  original parent's, its demo drawdown ≤ 1.25 × the parent's, its win rate is at least 10 points above the parent's,
  and rules 3 to 5 hold. It gets its own holdout look.
- **Before any holdout look** the Strategy Lab's edge critic attacks the frozen finalists.
- **Holdout reading, one look each:**
  - a replacement is adopted only if holdout demo ≥ P's and holdout demo drawdown ≤ 1.25 × P's;
  - a family D line becomes a forward-test candidate only if it has at least 30 holdout trades, expectancy above 0,
    a win rate at least 5 points above P's holdout win rate, and grade C or better on the official batch;
  - a version that passes on 2009-2017 but is negative on 2015-2017 is not adopted;
  - a parent with no holdout trades (no data before 2018) cannot be changed this round.
- **Ranking in the report:** demo return, drawdown, grade, win rate, with trades a year and the break-even win rate.

## Step 1: anatomy of the design trades
Run 2026-12-05. R is the trade's own stop distance. "Dip" = the lowest low of the first 5 sessions against the fill.

| Strategy | Trades | Win % | Avg R | Winners: median worst dip | Winners never past -0.5R | Winners gave back from peak | Stops (share) | Stopped within 5 sessions | Stops back above entry in 20 sessions | Stops reaching +1R in 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| 52-Week High Hold v8 | 806 | 36 | +0.53 | -0.33R | 65% | 2.04R | 31% | 45% | 28% | 18% |
| 52-Week High Hold Alt v3 | 662 | 34 | +0.80 | -0.39R | 58% | 2.06R | 44% | 34% | 29% | 17% |
| Calm Uptrend v4 | 783 | 22 | +0.40 | -0.21R | 92% | 2.05R | 4% | 32% | 35% | 13% |
| Elliott Wave 3 v11 | 501 | 30 | +0.77 | -0.36R | 64% | 2.91R | 27% | 36% | 22% | 13% |
| Foreign Accumulation | 1,509 | 25 | +0.18 | -0.22R | 86% | 1.43R | 11% | 35% | 35% | 21% |
| Near-High Squeeze Release | 463 | 38 | +0.41 | -0.40R | 60% | 2.20R | 34% | 42% | 35% | 23% |
| Turtle Breakout After Sweep | 864 | 38 | +0.39 | -0.37R | 63% | 2.12R | 37% | 41% | 40% | 27% |

The early dip (first 5 sessions, against the fill):

| Strategy | Dipped 0.25R: share | they win | they average | Never dipped 0.25R: win | average |
|---|---|---|---|---|---|
| 52-Week High Hold v8 | 74% | 27% | +0.12R | 64% | +1.68R |
| 52-Week High Hold Alt v3 | 76% | 25% | +0.21R | 65% | +2.68R |
| Calm Uptrend v4 | 66% | 10% | -0.09R | 44% | +1.35R |
| Elliott Wave 3 v11 | 76% | 22% | +0.36R | 55% | +2.05R |
| Foreign Accumulation | 63% | 14% | -0.17R | 42% | +0.78R |
| Near-High Squeeze Release | 77% | 31% | +0.20R | 61% | +1.12R |
| Turtle Breakout After Sweep | 77% | 29% | +0.11R | 71% | +1.35R |

What it says, before any variant:
- **Stop hunts are the minority.** After a stop, 22-40% of trades close back above the entry within 20 sessions and
  13-27% reach +1R. Most stopped trades were wrong, not hunted.
- **A better entry price is offered on the losers.** Three trades in four trade 0.25R below the fill inside 5
  sessions, and those win 10-31%. The trades that never offer the lower price win 42-71%. A limit below the signal
  buys the first group and misses the second.
- **Early entries are real.** 32-45% of stops come inside 5 sessions.
- **Winners give back about 2R** from their peak (median), and the time-stop exits are the largest winners, so
  the exits cut both ways.
- These are read after the fact. Whether a rule that waits for the hold still earns is step 2.

## Step 2: variants on the design set
Run 2026-12-05, 77 variants and 4 family W versions, all on the design set. Demo = one Rp 100 M account over the
design entries. R is each version's own stop, so compare demo and drawdown across stop sizes, not R.

**52-Week High Hold v8**

| Version | Trades | A year | Win % | Exp R | PF | Demo | Demo DD | Kept |
|---|---|---|---|---|---|---|---|---|
| parent | 806 | 90.6 | 36.5 | +0.526 | 1.95 | +407.9% | 16.4% | |
| A20 stop 2 ATR | 820 | 92.1 | 31.2 | +0.680 | 1.98 | +1170.3% | 15.0% | **yes** |
| A15 stop 1.5 ATR | 832 | 93.5 | 23.9 | +0.501 | 1.61 | +124.1% | 24.1% | no: demo below parent, drawdown, carried by a few stocks |
| B40 stop 4 ATR | 802 | 90.1 | 38.7 | +0.423 | 1.98 | +254.5% | 8.6% | no: demo below parent |
| C25 limit 0.25, 5 sessions | 559 | 62.8 | 31.8 | +0.438 | 1.68 | +412.9% | 21.7% | no: drawdown, carried by a few stocks |
| C50 limit 0.5, 5 sessions | 330 | 37.1 | 22.7 | +0.302 | 1.35 | +112.4% | 31.6% | no: demo below parent, too few trades, drawdown, carried by a few stocks |
| D3a hold 3 sessions, 0.25 | 315 | 35.4 | 41.3 | +0.561 | 2.24 | +213.8% | 12.2% | no: win rate not 10 points up |
| D3b hold 3 sessions, 0.5 | 551 | 61.9 | 37.4 | +0.452 | 1.95 | +181.7% | 10.0% | no: win rate not 10 points up |
| D5a hold 5 sessions, 0.25 | 254 | 28.5 | 39.4 | +0.379 | 1.8 | +59.3% | 11.4% | no: win rate not 10 points up |
| D5b hold 5 sessions, 0.5 | 489 | 54.9 | 35.8 | +0.363 | 1.75 | +109.4% | 16.7% | no: win rate not 10 points up |
| Et 2 ATR trail after +3R | 812 | 91.2 | 36.8 | +0.363 | 1.65 | +218.0% | 22.5% | no: demo below parent, drawdown |
| El lock +1R at +3R, +3R at +5R | 807 | 90.7 | 36.6 | +0.500 | 1.91 | +276.1% | 16.4% | no: demo below parent |
| W1 2 ATR stop, a third off at +1.5R, break-even | 825 | 92.7 | 44.6 | +0.374 | 1.63 | +215.7% | 12.6% | no: demo below parent, win rate not 10 points up |
| W2 2 ATR stop, half off at +2R, break-even | 823 | 92.5 | 39.4 | +0.345 | 1.54 | +256.8% | 12.9% | no: demo below parent, win rate not 10 points up |

**52-Week High Hold Alt v3**

| Version | Trades | A year | Win % | Exp R | PF | Demo | Demo DD | Kept |
|---|---|---|---|---|---|---|---|---|
| parent | 662 | 74.4 | 34.1 | +0.799 | 2.24 | +183.2% | 16.9% | |
| A20 stop 2 ATR | 674 | 75.7 | 27.4 | +1.016 | 2.33 | +232.1% | 19.7% | **yes** |
| A15 stop 1.5 ATR | 686 | 77.1 | 20.6 | +0.737 | 1.84 | +256.9% | 27.3% | no: drawdown, carried by a few stocks |
| B40 stop 4 ATR | 658 | 73.9 | 38.8 | +0.648 | 2.26 | +128.4% | 15.7% | no: demo below parent |
| C25 limit 0.25, 5 sessions | 464 | 52.1 | 26.9 | +0.645 | 1.86 | +43.3% | 25.8% | no: demo below parent, drawdown, carried by a few stocks |
| C50 limit 0.5, 5 sessions | 284 | 31.9 | 20.8 | +1.010 | 2.08 | +21.4% | 31.1% | no: demo below parent, too few trades, drawdown, carried by a few stocks |
| D3a hold 3 sessions, 0.25 | 277 | 31.1 | 37.9 | +0.922 | 2.69 | +201.7% | 16.7% | no: win rate not 10 points up |
| D3b hold 3 sessions, 0.5 | 469 | 52.7 | 36.0 | +0.610 | 2.06 | +148.6% | 13.0% | no: win rate not 10 points up |
| D5a hold 5 sessions, 0.25 | 223 | 25.1 | 37.7 | +0.549 | 2.0 | +85.5% | 12.6% | no: win rate not 10 points up |
| D5b hold 5 sessions, 0.5 | 401 | 45.1 | 34.2 | +0.392 | 1.68 | +58.5% | 12.8% | no: win rate not 10 points up |
| Et 2 ATR trail after +3R | 664 | 74.6 | 34.9 | +0.362 | 1.56 | +67.3% | 21.0% | no: demo below parent |
| El lock +1R at +3R, +3R at +5R | 662 | 74.4 | 34.4 | +0.762 | 2.18 | +138.1% | 19.8% | no: demo below parent |
| W1 2 ATR stop, a third off at +1.5R, break-even | 681 | 76.5 | 42.6 | +0.556 | 1.89 | +125.0% | 21.6% | no: demo below parent, drawdown, win rate not 10 points up |
| W2 2 ATR stop, half off at +2R, break-even | 677 | 76.1 | 36.9 | +0.449 | 1.65 | +64.1% | 20.9% | no: demo below parent, win rate not 10 points up |

**Calm Uptrend v4**

| Version | Trades | A year | Win % | Exp R | PF | Demo | Demo DD | Kept |
|---|---|---|---|---|---|---|---|---|
| parent | 783 | 88.0 | 22.1 | +0.403 | 2.23 | +286.5% | 13.2% | |
| A20 stop 2 ATR | 792 | 89.0 | 21.6 | +0.540 | 2.13 | +341.0% | 20.0% | no: drawdown, carried by a few stocks |
| A15 stop 1.5 ATR | 821 | 92.2 | 20.2 | +0.629 | 2.02 | +277.4% | 25.1% | no: demo below parent, drawdown, carried by a few stocks |
| B40 stop 4 ATR | 782 | 87.9 | 22.1 | +0.300 | 2.21 | +186.3% | 10.0% | no: demo below parent |
| C25 limit 0.25, 5 sessions | 529 | 59.4 | 28.4 | +0.221 | 1.8 | +78.8% | 11.4% | no: demo below parent, carried by a few stocks |
| C50 limit 0.5, 5 sessions | 257 | 28.9 | 39.3 | +0.422 | 2.36 | +57.5% | 10.5% | no: demo below parent, too few trades, carried by a few stocks |
| D3a hold 3 sessions, 0.25 | 445 | 50.0 | 28.5 | +0.513 | 2.44 | +94.1% | 10.6% | no: win rate not 10 points up |
| D3b hold 3 sessions, 0.5 | 672 | 75.5 | 27.5 | +0.369 | 2.2 | +82.9% | 13.5% | no: win rate not 10 points up |
| D5a hold 5 sessions, 0.25 | 345 | 38.8 | 28.7 | +0.475 | 2.23 | +94.3% | 9.0% | no: win rate not 10 points up |
| D5b hold 5 sessions, 0.5 | 592 | 66.5 | 27.7 | +0.369 | 2.13 | +72.9% | 10.8% | no: win rate not 10 points up |
| Et 2 ATR trail after +3R | 808 | 90.8 | 22.9 | +0.138 | 1.42 | +106.3% | 13.0% | no: demo below parent, gates |
| El lock +1R at +3R, +3R at +5R | 789 | 88.7 | 22.8 | +0.352 | 2.08 | +217.9% | 13.1% | no: demo below parent, carried by a few stocks |

**Elliott Wave 3 v11**

| Version | Trades | A year | Win % | Exp R | PF | Demo | Demo DD | Kept |
|---|---|---|---|---|---|---|---|---|
| parent | 501 | 56.3 | 29.7 | +0.768 | 2.43 | +732.4% | 10.4% | |
| A20 stop 2 ATR | 522 | 58.7 | 24.5 | +0.776 | 2.1 | +471.4% | 27.8% | no: demo below parent, drawdown |
| A15 stop 1.5 ATR | 548 | 61.6 | 19.3 | +0.755 | 1.92 | +274.0% | 20.4% | no: demo below parent, drawdown, carried by a few stocks |
| B40 stop 4 ATR | 492 | 55.3 | 31.7 | +0.621 | 2.49 | +417.8% | 9.1% | no: demo below parent |
| C25 limit 0.25, 5 sessions | 365 | 41.0 | 30.1 | +1.006 | 2.82 | +428.0% | 23.6% | no: demo below parent, drawdown |
| C50 limit 0.5, 5 sessions | 229 | 25.7 | 25.8 | +1.309 | 3.06 | +436.1% | 18.6% | no: demo below parent, too few trades, drawdown, carried by a few stocks |
| D3a hold 3 sessions, 0.25 | 221 | 24.8 | 40.7 | +1.007 | 3.33 | +241.8% | 7.9% | **yes** |
| D3b hold 3 sessions, 0.5 | 372 | 41.8 | 36.3 | +0.796 | 2.88 | +293.3% | 9.1% | no: win rate not 10 points up |
| D5a hold 5 sessions, 0.25 | 182 | 20.4 | 36.8 | +0.684 | 2.42 | +178.4% | 11.5% | no: win rate not 10 points up |
| D5b hold 5 sessions, 0.5 | 318 | 35.7 | 32.7 | +0.550 | 2.16 | +241.8% | 7.6% | no: win rate not 10 points up |
| Et 2 ATR trail after +3R | 512 | 57.5 | 30.9 | +0.333 | 1.62 | +99.0% | 17.7% | no: demo below parent, drawdown |
| El lock +1R at +3R, +3R at +5R | 503 | 56.5 | 30.6 | +0.573 | 2.07 | +256.1% | 10.8% | no: demo below parent |

**Foreign Accumulation**

| Version | Trades | A year | Win % | Exp R | PF | Demo | Demo DD | Kept |
|---|---|---|---|---|---|---|---|---|
| parent | 1509 | 169.6 | 24.7 | +0.184 | 1.49 | +23.6% | 11.3% | |
| A20 stop 2 ATR | 1538 | 172.8 | 23.1 | +0.261 | 1.5 | +11.3% | 16.7% | no: demo below parent, drawdown |
| A15 stop 1.5 ATR | 1571 | 176.5 | 21.5 | +0.352 | 1.54 | +20.4% | 20.2% | no: demo below parent, drawdown |
| B40 stop 4 ATR | 1500 | 168.5 | 25.5 | +0.145 | 1.5 | +7.0% | 8.9% | no: demo below parent, gates |
| C25 limit 0.25, 5 sessions | 919 | 103.3 | 29.6 | +0.060 | 1.16 | -7.6% | 22.7% | no: demo below parent, drawdown, gates |
| C50 limit 0.5, 5 sessions | 456 | 51.2 | 28.3 | -0.159 | 0.69 | -6.6% | 21.5% | no: demo below parent, too few trades, drawdown, gates |
| D3a hold 3 sessions, 0.25 | 817 | 91.8 | 27.9 | +0.244 | 1.59 | +23.1% | 11.5% | no: win rate not 10 points up |
| D3b hold 3 sessions, 0.5 | 1205 | 135.4 | 27.5 | +0.186 | 1.49 | +39.1% | 11.9% | no: win rate not 10 points up |
| D5a hold 5 sessions, 0.25 | 679 | 76.3 | 27.4 | +0.206 | 1.46 | +9.8% | 16.3% | no: win rate not 10 points up, drawdown |
| D5b hold 5 sessions, 0.5 | 1057 | 118.8 | 28.3 | +0.185 | 1.47 | +44.0% | 7.7% | no: win rate not 10 points up |
| Et 2 ATR trail after +3R | 1539 | 172.9 | 25.5 | +0.096 | 1.25 | -0.5% | 15.0% | no: demo below parent, drawdown, gates |
| El lock +1R at +3R, +3R at +5R | 1519 | 170.7 | 25.4 | +0.148 | 1.39 | +37.9% | 11.3% | no: gates |

**Near-High Squeeze Release**

| Version | Trades | A year | Win % | Exp R | PF | Demo | Demo DD | Kept |
|---|---|---|---|---|---|---|---|---|
| parent | 463 | 52.0 | 38.0 | +0.410 | 1.79 | +99.5% | 10.5% | |
| A20 stop 2 ATR | 481 | 54.0 | 33.9 | +0.416 | 1.64 | +68.8% | 14.2% | no: demo below parent, drawdown |
| A15 stop 1.5 ATR | 495 | 55.6 | 32.3 | +0.209 | 1.29 | +46.8% | 28.7% | no: demo below parent, drawdown, gates, carried by a few stocks |
| B40 stop 4 ATR | 453 | 50.9 | 39.7 | +0.386 | 1.93 | +115.0% | 6.0% | **yes** |
| C25 limit 0.25, 5 sessions | 336 | 37.8 | 39.6 | +0.601 | 2.05 | +119.5% | 18.1% | no: drawdown |
| C50 limit 0.5, 5 sessions | 209 | 23.5 | 38.8 | +0.647 | 1.94 | +39.4% | 25.8% | no: demo below parent, too few trades, drawdown, carried by a few stocks |
| D3a hold 3 sessions, 0.25 | 189 | 21.2 | 43.4 | +0.483 | 2.13 | +55.5% | 12.6% | no: win rate not 10 points up |
| D3b hold 3 sessions, 0.5 | 331 | 37.2 | 41.1 | +0.524 | 2.25 | +45.1% | 11.1% | no: win rate not 10 points up |
| D5a hold 5 sessions, 0.25 | 151 | 17.0 | 42.4 | +0.424 | 2.0 | +35.9% | 9.5% | no: win rate not 10 points up |
| D5b hold 5 sessions, 0.5 | 289 | 32.5 | 39.8 | +0.412 | 1.96 | +34.2% | 9.6% | no: win rate not 10 points up |
| Et 2 ATR trail after +3R | 465 | 52.2 | 38.1 | +0.285 | 1.55 | +91.7% | 10.3% | no: demo below parent |
| El lock +1R at +3R, +3R at +5R | 463 | 52.0 | 38.0 | +0.348 | 1.67 | +66.5% | 10.3% | no: demo below parent |

**Turtle Breakout After Sweep**

| Version | Trades | A year | Win % | Exp R | PF | Demo | Demo DD | Kept |
|---|---|---|---|---|---|---|---|---|
| parent | 864 | 97.1 | 38.4 | +0.392 | 1.73 | +83.8% | 9.7% | |
| A20 stop 2 ATR | 913 | 102.6 | 35.6 | +0.406 | 1.62 | +49.6% | 16.6% | no: demo below parent, drawdown |
| A15 stop 1.5 ATR | 989 | 111.1 | 32.1 | +0.305 | 1.41 | +1.3% | 20.0% | no: demo below parent, drawdown, carried by a few stocks |
| B40 stop 4 ATR | 855 | 96.1 | 39.4 | +0.360 | 1.85 | +46.1% | 5.9% | no: demo below parent |
| C25 limit 0.25, 5 sessions | 651 | 73.1 | 37.3 | +0.497 | 1.84 | +204.8% | 7.8% | **yes** |
| C50 limit 0.5, 5 sessions | 443 | 49.8 | 37.9 | +0.345 | 1.51 | +56.8% | 24.3% | no: demo below parent, too few trades, drawdown, carried by a few stocks |
| D3a hold 3 sessions, 0.25 | 371 | 41.7 | 40.2 | +0.354 | 1.74 | +68.6% | 8.7% | no: win rate not 10 points up |
| D3b hold 3 sessions, 0.5 | 576 | 64.7 | 36.5 | +0.383 | 1.76 | +92.1% | 7.0% | no: win rate not 10 points up |
| D5a hold 5 sessions, 0.25 | 304 | 34.2 | 38.8 | +0.311 | 1.67 | +63.8% | 6.1% | no: win rate not 10 points up |
| D5b hold 5 sessions, 0.5 | 505 | 56.7 | 33.5 | +0.249 | 1.48 | +94.9% | 5.2% | no: win rate not 10 points up, carried by a few stocks |
| Et 2 ATR trail after +3R | 879 | 98.8 | 38.7 | +0.349 | 1.65 | +113.0% | 13.6% | no: drawdown |
| El lock +1R at +3R, +3R at +5R | 866 | 97.3 | 38.7 | +0.370 | 1.7 | +66.9% | 9.7% | no: demo below parent |

Check: for all seven parents the entry rebuilt as one `sig` expression (V0) gives the parent's own trades, expectancy and demo.

### What each change did across the seven parents (design set)
| Change | Demo above the parent | Median demo against the parent | Win rate | Demo drawdown | Trades |
|---|---|---|---|---|---|
| A20 stop 2 ATR | 3 of 7 | × 0.69 | -3.7 points | +5.9 points | × 1.03 |
| A15 stop 1.5 ATR | 1 of 7 | × 0.47 | -7.7 | +11.1 | × 1.07 |
| B40 stop 4 ATR | 1 of 7 | × 0.62 | +1.8 | -3.5 | × 0.99 |
| C25 limit 0.25 | 3 of 7 | × 0.58 | 0.0 | +6.1 | × 0.70 |
| C50 limit 0.5 | 0 of 7 | × 0.28 | -1.4 | +10.7 | × 0.41 |
| D3a hold 3 sessions, 0.25 | 1 of 7 | × 0.56 | +5.2 | -1.2 | × 0.46 |
| D3b hold 3 sessions, 0.5 | 2 of 7 | × 0.45 | +2.7 | -1.8 | × 0.74 |
| D5a hold 5 sessions, 0.25 | 0 of 7 | × 0.36 | +4.0 | -1.7 | × 0.37 |
| D5b hold 5 sessions, 0.5 | 2 of 7 | × 0.33 | +1.2 | -2.6 | × 0.64 |
| Et 2 ATR trail after +3R | 1 of 7 | × 0.37 | +0.6 | +3.5 | × 1.02 |
| El lock +1R at +3R | 1 of 7 | × 0.75 | +0.4 | +0.4 | × 1.00 |

- **No change helps the typical strategy.** Every one of the 11 lowers the demo return on the median parent. Five of
  77 versions pass the keep rules, which is about what noise alone would leave, so each finalist is a suspect until
  the holdout says otherwise.
- **Smaller stop (A).** It lowers the win rate on all seven (2 ATR: -3.7 points, 1.5 ATR: -7.7) and deepens the
  drawdown. It raises the demo on the two 52-Week strategies and on Calm (Calm fails on drawdown). The R average
  rises because R is smaller; the account does not follow.
- **Wider stop (B).** A few more wins (+1.8 points), a shallower drawdown, less money. Consistent with step 1: the
  stops are mostly not hunts.
- **Limit entry (C).** A limit 0.25 of the way to the stop fills about 70% of the signals and misses the ones that
  leave at once. The deeper limit (0.5) is the worst change tested: under a third of the demo. The Turtle result is
  the one exception.
- **Hold entry (D).** The after-the-fact 61-71% win rate of the trades that never dip shrinks to +1 to +5 points
  when it has to be traded: by the time the hold is known, the first move is gone. It halves the trades and the demo.
- **Exits (E).** A tighter trail after +3R or a locked stop gives back less on paper and earns less: the trades it
  cuts are the ones that go on to +5R and more.
- **Win-rate exits (W)** on the two kept 2 ATR versions: selling a third at +1.5R lifts the win rate by 8 points
  (36.5% to 44.6% on 52-Week v8, 34.1% to 42.6% on Alt v3) and cuts the demo to about half (+408% to +216%, +183%
  to +125%). Not kept.

### Family G: linked strategies (design set)
| Strategy | Linked trades | Win % | Avg R | Alone | Win % | Avg R |
|---|---|---|---|---|---|---|
| 52-Week High Hold v8 | 667 | 37.8 | +0.59 | 139 | 30.2 | +0.24 |
| 52-Week High Hold Alt v3 | 508 | 35.0 | +1.04 | 154 | 31.2 | -0.01 |
| Calm Uptrend v4 | 384 | 24.5 | +0.53 | 399 | 19.8 | +0.28 |
| Elliott Wave 3 v11 | 299 | 33.4 | +1.02 | 202 | 24.3 | +0.40 |
| Foreign Accumulation | 269 | 29.4 | +0.40 | 1,240 | 23.6 | +0.14 |
| Near-High Squeeze Release | 299 | 39.8 | +0.55 | 164 | 34.8 | +0.16 |
| Turtle Breakout After Sweep | 515 | 39.4 | +0.48 | 349 | 37.0 | +0.27 |

- Linked trades average more R in 7 of 7 strategies, but they win only 1 to 5 points more often. The rule asked for
  10 points, so **no link goes to a build**.
- Most links are siblings, not independent evidence: 439 of Alt v3's 508 linked trades are linked to 52-Week v8,
  whose only extra rule is the 12-month gain above 26.9%. "Linked" there means "Alt v3 plus v8's momentum rule".
- All seven on one demo account (a stock held by one strategy is not bought by another): +665.8% with a 15.0%
  drawdown, taking 890 of 3,322 trades. That is below Elliott W3 v11 alone (+732.4%, 10.4%) and above 52-Week v8 alone
  (+407.9%, 16.4%). The 5% open-risk room is already full with one strategy, so more strategies add few trades.
- Open lead, not acted on: dropping the "alone" trades raised the R average everywhere. Testing that as a rule
  costs one more holdout look per strategy. Rassam's call.

## Edge critic, before any holdout look
The Strategy Lab's edge critic read the five finalists on design trades only (200 reorderings of same-day entries
for every noise band; no holdout figure was computed).

| Finalist | Critic | Strongest reason against |
|---|---|---|
| 52-Week v8, stop 2 ATR | look, with a condition | The gain is position size. Sized like the parent its trades make a median +398% against +378%. Net gain a trade falls 6.72% to 5.56%; the 20% position cap binds on 10.6% of trades (parent 1.5%). The official +1,170% is above its own 95th percentile of reorderings (median +764%). With the pre-2015 open quirk copied onto the design set its drawdown is 1.31 × the parent's. |
| 52-Week Alt v3, stop 2 ATR | look, with a condition; one hypothesis with the row above | At the parent's size the gain is inside the parent's own band (median 180 against 152, band 111-206). Median drawdown 1.23 × the parent's. |
| Elliott W3 v11, hold 3 sessions | **no look** | 197 of 221 trades (89%) enter while the parent already holds the stock: an add-on, not a new line. The +11.0-point win lift clears the bar by 1; the best of 28 hold-entry runs by chance would be about +9.4. Family D was designed after reading the step 1 trades. |
| Squeeze, stop 4 ATR | **no look** | Ordering noise: it beats the parent in 47% of reorderings (medians +108% and +107%). |
| Turtle, limit 0.25 | look, with a condition | Real at equal size (median +126% against +59%), but without 2021 and 2025 it makes +38% against +39%. 119 fills (18%) are touches (the low went at most one tick past the limit) and those win 43.7% against 35.9%. The open quirk inflates it (+320% against +49%). |

Also from the critic: causality is clean (family D reads closed bars only; `entry.limit` counts a touch as a fill
with no queue). A version that equals its parent passes rule 1 half the time, so 4 kept of 53 replacement runs is
near chance. Stop exits on days that fell 6.5% or more and closed at the low rise from 45 to 60 (v8) and 35 to 53
(Alt v3) with the 2 ATR stop; at a locked lower limit those exits may not fill, and the engine assumes they do. The
demo drawdown counts closed trades only.

**Holdout reading, tightened before the looks (my decision, following the critic):**
- Three looks: the two 2 ATR versions and Turtle with the limit. Elliott's hold entry and Squeeze's wider stop get
  no look and are not adopted.
- Decided on **2015-2017 entries only** (real open prices). 2009-2017 is shown, not used.
- Compared on the **median of 200 reorderings** of same-day entries, the parent rerun the same way: median demo ≥ the
  parent's median and median drawdown ≤ 1.25 × the parent's.
- Turtle with the limit is read **without its touch-only fills** (low at most one tick past the limit, today's tick
  table on Yahoo's adjusted prices, so approximate).
- Script: `scripts/research/idx_round7_holdout.py`.

## Holdout looks
Run once, 2026-12-05 (`scripts/research/idx_round7_holdout.py`, trades saved in `idx_round7_specs/holdout/`).
Decided on 2015-2017 entries. "Median" = the median of 200 reorderings of same-day entries, with the 5th to 95th
percentile in brackets.

| 2015-2017 entries | Trades | Win % | Exp R | PF | Median demo | Median drawdown | Limit (1.25 × parent) | Verdict |
|---|---|---|---|---|---|---|---|---|
| 52-Week v8 (parent) | 139 | 36.7 | +0.233 | 1.49 | +13.0% [+7.1, +20.3] | 6.5% | | |
| 52-Week v8, stop 2 ATR | 145 | 29.7 | +0.250 | 1.37 | +18.1% [+7.2, +30.6] | 8.1% | 8.1% | **adopted, at the edge** |
| 52-Week Alt v3 (parent) | 125 | 36.0 | +0.159 | 1.30 | +14.4% [+11.1, +17.2] | 7.9% | | |
| 52-Week Alt v3, stop 2 ATR | 128 | 28.1 | +0.224 | 1.31 | +15.2% [+10.1, +19.3] | 13.0% | 9.9% | not adopted: drawdown |
| Turtle (parent) | 111 | 36.9 | +0.299 | 1.67 | +9.6% [+8.4, +15.9] | 4.7% | | |
| Turtle, limit 0.25, every fill | 76 | 44.7 | +0.162 | 1.33 | +6.7% [+4.4, +9.3] | 6.9% | | (shown) |
| Turtle, limit 0.25, no touch fills | 57 | 43.9 | +0.309 | 1.62 | +15.8% [+12.1, +16.6] | 6.3% | 5.9% | not adopted: drawdown |

Shown, not used (2009-2017, where the open before 2015 is mostly a copy of the close):

| 2009-2017 entries | Trades | Win % | Exp R | Median demo | Median drawdown |
|---|---|---|---|---|---|
| 52-Week v8 (parent) | 550 | 41.5 | +0.349 | +65.0% | 9.2% |
| 52-Week v8, stop 2 ATR | 563 | 34.1 | +0.359 | +91.7% | 10.8% |
| 52-Week Alt v3 (parent) | 473 | 38.3 | +0.246 | +46.5% | 12.2% |
| 52-Week Alt v3, stop 2 ATR | 485 | 30.5 | +0.275 | +15.6% | 19.1% |
| Turtle (parent) | 555 | 45.6 | +0.456 | +40.1% | 11.2% |
| Turtle, limit 0.25 | 407 | 44.5 | +0.466 | +60.6% | 8.3% |

- **52-Week High Hold with a 2 ATR stop passes, barely.** Median demo +18.1% against +13.0% over three years, and its
  drawdown sits exactly on the limit. The two bands overlap almost fully. It is filed as
  `strategies/idx-52w-high-hold-v9.yaml` at `backtesting`. v8 keeps the forward test Rassam gave it (D-104); moving
  the forward test to v9 is his call.
- **What v9 costs:** the win rate falls from 36.7% to 29.7% (design: 36.5% to 31.2%). That is the opposite of the
  high win rate Rassam asked for. The gain is position size (critic), so it is more money for the same idea with
  more stop-outs, not a better idea.
- **The sibling fails.** The same stop on Alt v3 deepens the drawdown past the limit on 2015-2017 and loses two
  thirds of the demo on 2009-2017. The critic asked to read the two as one hypothesis: one pass at the edge and one
  fail is weak support.
- **Turtle with a limit entry is not adopted.** With every fill it earns less than the parent on 2015-2017 (+6.7%
  against +9.6%), and 57 to 76 trades is too few to say more.
- **Official batches for v9** (All IDX, junk filter on): window 2009-2017 (its own out-of-sample is about 2015-2017):
  124 trades, +0.26R, 6 of 6 gates (job b1f8530ab222). Whole window 2009-2026: 434 out-of-sample trades, +0.73R, win
  30.2%, pooled drawdown 20.2%, 6 of 6 gates, demo +319.3% with a 16.3% drawdown that crosses the 15% halt line on
  2026-06-25 (job bed7e0088738). App grade **A (83.4)**; v8 is A (84.5). The whole-window out-of-sample sits inside the
  design set, so that grade ranks v9, it does not test it.
- The v8 parent rerun gives 550 holdout trades against 555 in round 6 (+0.349R against +0.35R): the pump skip list
  changed in between.
- Looks counted this round: 3 holdout looks on IDX, 1 on the crypto swing plans. 81 design-set versions on IDX, 12 on
  the crypto plans.

## What Rassam's five points come to
| His point | IDX daily strategies (7) | Crypto limit plans |
|---|---|---|
| Smaller stop | Raised the design demo on 3 of 7; one survives its holdout look, at the edge, with a lower win rate. | Worse over six years on intraday; no gain on swing. |
| Better entry (limit) | Buys the trades that fail. 1 of 14 versions kept, then failed its look. | Already the plan's entry; a deeper limit was worse on the paper trades too. |
| Higher take-profit, later exit | 0 of 14 kept. Tighter trails and locks cut the big winners. | A farther target only adds market direction. |
| Early entries | Waiting 3 to 5 sessions lifts the win rate 1 to 5 points and halves the return. | Lower-timeframe confirmation failed (2026-12-03). |
| Stop hunts | 22-40% of stops come back above the entry; a wider stop loses on 6 of 7. | 32% reach the target later, after 0.78R past the stop; a stop that wide earns less. |

**A high win rate with profit was not found.** Every change that raised the win rate (wider stop, hold entry,
partial exits) lowered the return, and the one change that raised the return lowered the win rate. These trend
strategies need few wins to break even, so a 30-40% win rate is a profit, not a fault (design trades):

| Strategy | Win % | Average win | Average loss | Break-even win % |
|---|---|---|---|---|
| 52-Week High Hold v8 | 36.5 | 2.96R | 0.87R | 22.8 |
| 52-Week High Hold v9 (2 ATR stop) | 31.2 | 4.40R | 1.01R | 18.6 |
| 52-Week High Hold Alt v3 | 34.1 | 4.23R | 0.98R | 18.8 |
| Elliott Wave 3 v11 | 29.7 | 4.39R | 0.76R | 14.8 |
| Near-High Squeeze Release | 38.0 | 2.44R | 0.83R | 25.5 |
| Turtle Breakout After Sweep | 38.4 | 2.41R | 0.87R | 26.5 |

Evidence notes written this round (literature, no measured edge of their own): [[Stop-Loss Placement and Width]],
[[Breakout Entry Timing and Failed Breakouts]], [[Profit Taking and Exit Types]], [[Combining Signals and Confluence]],
and dated sections in [[Liquidity Sweep]] and [[IDX]]. They agree with the measurements above.

## Crypto
No new search. Each of Rassam's five points was already measured on crypto and did worse than the plain version:
smaller stops and limit entries (D-136), lower-timeframe confirmation entries
([[2026-12-03 Lower-timeframe confirmation entries]]), wider stops, stops past equal highs and lows, 0.5 / 0.618 / 0.75
entries (D-152), exit plans (D-119, D-128), the level-limit plans on 2020-2026 (D-157). The 2024-07 to 2026-11 months
have been read many times; the next honest test needs months from 2026-12 on.

One thing was not measured before: the bot's level-limit plans with a smaller stop or a farther target. It gets a
test because the plan history already exists ([[2026-12-05 Bot level-limit plans, 2020-2026 backtest]]) and the
changes are Rassam's own.
- **Paper trades first** (`scripts/research/paper_trade_anatomy.py`): every closed paper trade replayed on 1-minute
  bars with one thing changed. A description of one week, not a test.
- **History, declared before it was run** (`scripts/research/crypto_round7/limits_hist/variants.py`): every stored
  plan rerun with the stop at 0.5 or 0.75 of its distance, or the target at 1.5, 2 or 3 times its distance, exit style
  hold. Design = plans decided before 2024-07-01. A variant passes the design set if its R a plan is above 0 with
  t above 2 on both sides, or on one side with the other side not below the plain plan. Only a variant that passes
  gets one look at 2024-07 on, and it is kept only if that is above 0 too. The plain plan's 2024-07 figures are
  already known (D-157), so this is a weaker holdout than a fresh one.

### Paper trades, 2026-11-28 to 2026-12-04 (228 of 229 closed trades replayed; one had no target)
R a trade, ± one standard error by trade. The trades come from five entry days, so the real uncertainty is wider.

| Change | All 228 | Level limits, intraday (169) | ICT Sweep CISD POI (44, one entry day) |
|---|---|---|---|
| As traded | -0.01 ± 0.09, win 39% | +0.08 ± 0.11, win 43% | -0.31 ± 0.23, win 23% |
| Plan held (first stop, first target) | +0.05 ± 0.10, win 36% | +0.17 ± 0.11, win 41% | -0.26 ± 0.23, win 23% |
| Stop × 0.5 | +0.12 ± 0.14, win 25% | +0.31 ± 0.17, win 28% | -0.60 ± 0.25, win 9% |
| Stop × 0.75 | +0.09 ± 0.12, win 32% | +0.27 ± 0.14, win 37% | -0.48 ± 0.23, win 14% |
| Stop × 1.5 | +0.03 ± 0.08, win 45% | +0.09 ± 0.09, win 49% | -0.23 ± 0.19, win 32% |
| Stop × 2 | +0.00 ± 0.07, win 51% | +0.06 ± 0.08, win 54% | -0.19 ± 0.16, win 39% |
| Target × 0.5 | +0.01 ± 0.07, win 52% | +0.07 ± 0.08, win 56% | -0.20 ± 0.18, win 36% |
| Target × 1.5 | +0.15 ± 0.12, win 30% | +0.27 ± 0.15, win 33% | -0.13 ± 0.29, win 20% |
| Target × 2 | +0.16 ± 0.14, win 25% | +0.32 ± 0.17, win 28% | -0.33 ± 0.28, win 14% |
| Target × 3 | +0.41 ± 0.18, win 23% | +0.68 ± 0.23, win 27% | -0.46 ± 0.27, win 11% |
| Entry 0.25R better | -0.03 ± 0.11, filled 85% | +0.04 ± 0.13, filled 82% | -0.17 ± 0.28, filled 95% |
| Entry 0.5R better | -0.10 ± 0.13, filled 75% | -0.06 ± 0.15, filled 72% | -0.02 ± 0.39, filled 91% |

- Of 145 plan stop-outs, 46 (32%) reached the target inside 48 hours, after going a median 0.78R past the stop.
  A stop wide enough to survive that is the "stop × 2" row: more wins, less money.
- The 88 winners went a median 0.32R against the entry first; 64% never went past -0.5R.
- On this week Rassam's reading holds for the limit plans: a smaller stop and a farther target both earned more, a
  better entry price did not. The win rate fell with every change that earned more (41% to 27-28%).
- The ICT trades lose under every change. That strategy is already retired (D-150).

### The same changes on 2020-2026 (design: plans decided before 2024-07-01)
Check first: the unchanged plan reruns to the stored result (largest difference 0.000R on 707,093 intraday plans,
0.003R on 73,814 swing plans).

| Intraday (429,764 design plans) | Long: R a plan | t | Win % of fills | Short: R a plan | t | Win % |
|---|---|---|---|---|---|---|
| Plain | -0.035 | -16.7 | 35.0 | -0.074 | -34.3 | 32.3 |
| Stop × 0.5 | -0.100 | -32.9 | 21.0 | -0.139 | -44.7 | 19.6 |
| Stop × 0.75 | -0.052 | -21.3 | 28.9 | -0.092 | -36.6 | 26.7 |
| Target × 1.5 | -0.039 | -13.5 | 26.6 | -0.098 | -33.4 | 23.8 |
| Target × 2 | -0.031 | -8.9 | 21.7 | -0.109 | -30.8 | 18.8 |
| Target × 3 | -0.016 | -3.4 | 16.0 | -0.122 | -26.3 | 13.1 |

| Swing (45,057 design plans) | Long: R a plan | t | Win % | Short: R a plan | t | Win % |
|---|---|---|---|---|---|---|
| Plain | +0.099 | +13.0 | 31.8 | -0.048 | -5.6 | 22.8 |
| Stop × 0.5 | +0.110 | +9.8 | 18.9 | -0.039 | -3.2 | 13.7 |
| Stop × 0.75 | +0.107 | +11.9 | 26.0 | -0.040 | -4.0 | 18.7 |
| Target × 1.5 | +0.145 | +10.7 | 24.4 | -0.076 | -5.6 | 16.3 |
| Target × 2 | +0.188 | +10.7 | 20.4 | -0.117 | -7.3 | 12.8 |
| Target × 3 | +0.272 | +11.0 | 16.1 | -0.171 | -9.7 | 10.6 |

- **Intraday: no version passes.** Every one loses on both sides. A smaller stop is clearly worse over six years
  (-0.100R against -0.035R), the opposite of the paper week. A 3x target loses less on longs and more on shorts.
  No holdout look.
- **Swing: a farther target only raises the bet on the market's direction** (longs up, shorts down by about as
  much), so it fails. The half stop passed the design rule by a hair (+0.011R on longs, shorts no worse) and got
  its one look at 2024-07 on: long -0.042R a plan (plain -0.036R), short +0.092R (plain +0.082R). Longs are
  below 0, so it is **not kept**. The sign flip between the two periods is the market's direction again (D-157).
- **Reading:** the paper week was a week in which price ran. Over six years the same changes do not turn the plans
  into a profit, and the smaller stop costs money on the intraday plans. Nothing in the bot's settings was changed.

## Follow-up: the confirmed-trades rule (Rassam, 2026-12-05: "keep v8, test the confirmed trades rule")
Protocol, written before the rule was built or run. `scripts/research/idx_round7_confirm.py`.
- **The rule (version G), one per parent:** the parent's own entry, plus "at least one of the other six strategies'
  whole entry (rules and confluence score) was true on this stock on one of the last 20 sessions, today included".
  The other strategies' indicators are copied into the file under a prefix, so it is one real rule the engine and the
  live scan can read. Closed bars only. It differs from the screen above, which read finished trades (30 days, or
  holding the stock that day).
- **Shown, not eligible (G2), for the two 52-Week strategies only:** the same rule without the sibling (v8 does not
  count for Alt v3 and Alt v3 does not count for v8), to see how much of the link is the sibling.
- **Kept on the design set (entries 2018-2026)** only if all hold, each read on 200 reorderings of same-day entries
  (the critic's lesson: one ordering passes by chance half the time):
  1. median demo ≥ the parent's 75th percentile;
  2. median drawdown ≤ 1.25 × the parent's median drawdown;
  3. trades a year ≥ 0.6 × the parent's and at least 100 design trades;
  4. expectancy ≥ +0.15R and profit factor ≥ 1.3; passes the two "carried by a few stocks" tests if the parent does;
  5. without the 2021 and 2025 entries its median demo is still ≥ the parent's median without them.
- **Holdout, one look per kept version, 2015-2017 entries:** at least 30 trades, median demo ≥ the parent's median,
  median drawdown ≤ 1.25 × the parent's. 2009-2017 is shown, not used. Foreign-flow data does not reach back to those
  years, so Foreign Accumulation cannot confirm anything there; that is how the rule would have traded.
- **No edge critic call this time** (my choice, to spend no credits): its checks from the first pass are conditions
  1, 2 and 5 above.
- Holdout trades are written to disk by the run and not opened until a version is kept.

### Design set (entries 2018-2026), 200 reorderings each
| Strategy | Version | Trades (a year) | Win % | Exp R | Median demo [25th, 75th] | Median drawdown | Without 2021, 2025 | Kept |
|---|---|---|---|---|---|---|---|---|
| 52-Week High Hold v8 | parent | 806 (90.6) | 36.5 | +0.526 | +377% [+328, +412] | 16.3% | +58% | |
| | G confirmed | 679 (76.3) | 37.6 | +0.550 | +399% [+369, +430] | 12.8% | +125% | no: demo not above the parent's 75th percentile |
| | G2 no sibling | 549 (61.7) | 38.1 | +0.536 | +276% [+259, +297] | 11.6% | +82% | shown only |
| 52-Week High Hold Alt v3 | parent | 662 (74.4) | 34.1 | +0.799 | +152% [+134, +172] | 17.4% | -4% | |
| | G confirmed | 507 (57.0) | 35.7 | +1.044 | +423% [+409, +437] | 15.4% | +70% | **yes** |
| | G2 no sibling | 380 (42.7) | 36.8 | +0.960 | +424% [+418, +433] | 11.8% | +46% | shown only |
| Calm Uptrend v4 | parent | 783 (88.0) | 22.1 | +0.403 | +299% [+239, +372] | 13.9% | +68% | |
| | G confirmed | 298 (33.5) | 25.8 | +0.637 | +90% [+87, +94] | 10.9% | +8% | no: demo, trades, carried by a few stocks, no gain without the two years |
| Elliott Wave 3 v11 | parent | 501 (56.3) | 29.7 | +0.768 | +624% [+568, +696] | 10.4% | +136% | |
| | G confirmed | 307 (34.5) | 33.9 | +1.033 | +694% [+686, +703] | 7.5% | +96% | no: demo below the 75th percentile, no gain without the two years |
| Foreign Accumulation | parent | 1,509 (169.6) | 24.7 | +0.184 | +16% [+5, +29] | 15.4% | -14% | |
| | G confirmed | 289 (32.5) | 32.9 | +0.347 | +68% [+60, +74] | 8.8% | +7% | no: 19% of the parent's trades |
| Near-High Squeeze Release | parent | 466 (52.4) | 38.0 | +0.404 | +106% [+95, +122] | 10.6% | +68% | |
| | G confirmed | 289 (32.5) | 39.1 | +0.504 | +84% [+72, +91] | 14.2% | +43% | no: demo, drawdown, no gain without the two years |
| Turtle Breakout After Sweep | parent | 868 (97.5) | 38.5 | +0.395 | +68% [+54, +81] | 13.1% | +39% | |
| | G confirmed | 607 (68.2) | 38.7 | +0.455 | +75% [+62, +88] | 11.2% | +43% | no: demo not above the parent's 75th percentile |

- The rule raises the R average on all seven (as the screen did) and lifts the win rate by 0.2 to 8 points. The
  account's median demo is higher on 5 of 7 and clearly higher on one, Alt v3 (and there the sibling is not the reason: without
  v8 as a confirmer the result is the same).
- Squeeze and Turtle show 3 and 4 more parent trades than this morning's run: the pump skip list changed in between.

### Holdout, one look: 52-Week High Hold Alt v3 with the rule (2015-2017 entries)
| | Trades | Win % | Exp R | PF | Median demo [5th, 95th] | Median drawdown |
|---|---|---|---|---|---|---|
| Parent | 125 | 36.0 | +0.159 | 1.30 | +14.4% [+11.1, +17.2] | 7.9% |
| With the confirmed rule | 77 | 33.8 | +0.273 | 1.54 | +10.8% [+9.4, +12.7] | 7.2% |

Shown, not used (2009-2017): parent 473 trades, +0.246R, median demo +46.5%; with the rule 374 trades, +0.360R,
median demo +35.7%.

- **Not adopted.** On unseen years the rule keeps the better trades (R a trade up by about 0.11) and loses the
  account money, because it takes 48 fewer trades in three years. The win rate did not rise (33.8% against 36.0%).
- The design result (+423% against +152%) did not carry over. It is the same pattern as the rest of the round: a
  filter that looks strong on 2018-2026 earns less on years it has not seen.
- No strategy file was made. The research specs stay in `scripts/research/idx_round7_specs/confirm/`.
- Looks this round, total: 4 on IDX, 1 on the crypto swing plans. Design versions: 90 on IDX.
