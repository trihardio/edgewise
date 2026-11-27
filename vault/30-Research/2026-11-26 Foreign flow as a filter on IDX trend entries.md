---
type: research
status: draft
market: idx
tags: [research, idx, foreign-flow, strategy-design]
source: claude
updated: 2026-11-26
---
# Foreign flow as a filter on IDX trend entries (2026-11-26)

Question: does foreign investors' net buying improve the entry signals the core swing strategies already use? The stand-alone
version passed weakly in [[2026-11-26 Four new IDX ideas, event study]] (see [[IDX Foreign Accumulation]]). This study asks the
narrower question: used as a filter on two existing signals. Code: `scripts/research/idx_foreign_filter.py`. Every parameter
was fixed before any result was seen. No tuning. A null result counts.

## Verdict
Pass rules were fixed in advance. Both samples, at least 30 trades per group per sample, and the out-of-sample interval
midpoint on the right side of zero.

- **HIGH250, "use foreign flow as a filter": fails.** In sample the accumulating group is worse than all trades
  (-1.46% vs +1.55%, n = 87). Out of sample it is better (+3.97% vs +0.22%, n = 65, diff +3.75 pp, interval -1.93 to
  +11.52). The sign flips between samples. The neutral group did best in sample (+6.52%).
- **HIGH250, "avoid foreign distribution": fails.** Only 6 trades in sample and 8 out of sample (30 needed). The point
  estimates are bad (-9.26%, -8.91%) but 14 trades prove nothing.
- **HIGH60B, "use foreign flow as a filter": passes the letter of the rule, not the spirit.** Accumulating beats all trades
  in both samples (in sample +4.23% vs +3.28%, n = 84; out of sample +2.37% vs +1.93%, n = 99). The out-of-sample
  difference is +0.44 pp with interval -5.55 to +6.37. The midpoint is +0.41, so the rule is met, but the interval is wide
  and the gain is under half a point. The F60 robustness check reverses it (out of sample -1.18% vs +1.93%).
- **HIGH60B, "avoid foreign distribution": fails.** Distributing is below all in both samples (in sample +0.59% vs
  +3.28%; out of sample -2.98% vs +1.93%), but in sample only 24 trades (30 needed). Out-of-sample diff -4.91 pp,
  interval -12.60 to +3.50. Closest to passing of the four. With F60 it does pass the rule (n = 41 and 34, out-of-sample
  diff -4.84, interval -14.59 to +4.93), but F60 is the robustness check, not the main test.

Bottom line: foreign flow does not reliably improve these entries. The one pass is thin and does not survive the F60 check
or the bottom half of the universe.

## What was measured
- Data: IDX daily panel 2021-11-23 to 2026-11-25 (1202 sessions, 982 stocks, liquid mask `ctx.f["liquid"]`). Foreign
  figures were present on every liquid stock-day. Foreign net value = (fbuy - fsell) x unadjusted close; fbuy and fsell
  are shares.
- **HIGH250:** close is the highest close of 250 sessions; the highest close of the 250 sessions ending 20 sessions earlier
  was not exceeded in the 19 sessions between (t-19 to t-1; today is the break itself); 50-session average above
  200-session average. A first break after a base.
- **HIGH60B:** close is the highest close of 60 sessions; close above the 200-session average (100-session if under 200
  sessions of history: 10 of 504 trades, 2.0%); market breadth above 50% ([[Market Breadth]]: share of priced stocks above
  their own 50-session average).
- **Exit (both):** first of: stop touch at entry - 3 x ATR(14) (gap through = fill at the open); a close below the
  50-session average after at least 5 sessions (exit next open); the close of the 60th session. One open trade per stock
  per signal. Entry at the next session's open. Cost 0.6% per round trip.
- **Foreign measure:** F20 = foreign net value over the last 20 sessions / traded value over the same 20 sessions, at the
  signal bar. Day t's figure is published after the close, used for entry at t+1. Groups: accumulating F20 >= +0.05;
  neutral between; distributing F20 <= -0.05. F60 is the same over 60 sessions.
- **Samples:** in sample = first 70% of sessions (entries before 2025-06-02); out of sample = after. Signals need 250
  sessions of history, so the in-sample trades start in late 2022.
- **Intervals:** 95% bootstrap, 2000 draws, resampling entry months (clusters) with replacement; the difference is mean
  of group minus mean of all trades in the same sample. "All" is every trade of that signal (none lacked an F20).
- **Checks run:** the simulator self-test, and a causality test (signals, F20, F60 and rankings computed on the first 900
  sessions equal the same rows computed on all sessions).
- Not modelled: tick size, daily price limits (auto-rejection), lot size. A stop fill at the stop level may be easier than
  real life on illiquid stocks.

## Main table (F20)
Net % per trade after 0.6% cost. R = net profit / (3 ATR risk). Diff = group mean minus all-trades mean, in percentage
points, with 95% interval.

| signal | sample | group | n | stocks | mean net % | median % | win | mean R | diff vs all [95% CI] |
|---|---|---|---|---|---|---|---|---|---|
| HIGH250 | IS | all | 159 | 91 | +1.55 | -5.52 | 28% | +0.11 | |
| HIGH250 | IS | accumulating | 87 | 60 | -1.46 | -5.52 | 28% | -0.11 | -3.02 [-9.00, +1.37] |
| HIGH250 | IS | neutral | 66 | 49 | +6.52 | -5.36 | 32% | +0.48 | |
| HIGH250 | IS | distributing | 6 | 6 | -9.26 | -10.04 | 0% | -0.89 | -10.82 [-17.04, -5.90] |
| HIGH250 | OOS | all | 154 | 103 | +0.22 | -9.65 | 29% | +0.09 | |
| HIGH250 | OOS | accumulating | 65 | 52 | +3.97 | -6.36 | 35% | +0.22 | +3.75 [-1.93, +11.52] |
| HIGH250 | OOS | neutral | 81 | 65 | -1.89 | -12.81 | 26% | +0.06 | |
| HIGH250 | OOS | distributing | 8 | 8 | -8.91 | -9.41 | 12% | -0.72 | -9.13 [-17.94, -1.66] |
| HIGH60B | IS | all | 191 | 131 | +3.28 | -4.45 | 34% | +0.24 | |
| HIGH60B | IS | accumulating | 84 | 67 | +4.23 | -3.09 | 39% | +0.31 | +0.95 [-1.00, +2.86] |
| HIGH60B | IS | neutral | 83 | 69 | +3.10 | -5.48 | 28% | +0.22 | -0.18 [-2.05, +1.93] |
| HIGH60B | IS | distributing | 24 | 24 | +0.59 | -2.31 | 38% | +0.06 | -2.69 [-7.13, +3.80] |
| HIGH60B | OOS | all | 313 | 174 | +1.93 | -9.61 | 27% | +0.14 | |
| HIGH60B | OOS | accumulating | 99 | 72 | +2.37 | -7.39 | 30% | +0.09 | +0.44 [-5.55, +6.37] |
| HIGH60B | OOS | neutral | 181 | 123 | +2.58 | -10.99 | 27% | +0.23 | +0.65 [-3.10, +4.13] |
| HIGH60B | OOS | distributing | 33 | 33 | -2.98 | -9.00 | 21% | -0.13 | -4.91 [-12.60, +3.50] |

Neutral differences for HIGH250 (+4.96 [-1.19, +12.85] in sample; -2.11 [-6.41, +2.81] out of sample) are shown only to
note that the middle group swings as much as the others. Raw signals: HIGH250 449 stock-days on 309 dates, 313 trades
(122 locked by an open trade); HIGH60B 2391 stock-days on 206 dates, 504 trades (1826 locked). HIGH60B signals cluster in
a few broad-market stretches, so its 504 trades are far fewer independent bets than the count suggests.

### By entry year (F20), n / mean net %
| signal | year | all | accumulating | neutral | distributing |
|---|---|---|---|---|---|
| HIGH250 | 2023 | 52 / -2.87 | 25 / -0.18 | 24 / -4.95 | 3 / -8.65 |
| HIGH250 | 2024 | 88 / +0.42 | 55 / -1.90 | 30 / +5.70 | 3 / -9.87 |
| HIGH250 | 2025 | 115 / +8.68 | 47 / +8.76 | 65 / +9.31 | 3 / -6.30 |
| HIGH250 | 2026 | 58 / -10.42 | 25 / -6.88 | 28 / -13.58 | 5 / -10.47 |
| HIGH60B | 2023 | 29 / -5.76 | 15 / -3.79 | 13 / -7.45 | 1 / -13.26 |
| HIGH60B | 2024 | 126 / +2.95 | 58 / +4.12 | 54 / +2.42 | 14 / +0.18 |
| HIGH60B | 2025 | 217 / +11.09 | 69 / +10.11 | 127 / +12.60 | 21 / +5.16 |
| HIGH60B | 2026 | 132 / -10.46 | 41 / -7.05 | 70 / -12.99 | 21 / -8.65 |

For HIGH60B the accumulating group beats "all" in 3 of 4 years and the distributing group is below "all" in 3 of 4 years
(not 2026). The gaps are small next to the year-to-year swing (+11% in 2025, -10% in 2026). HIGH250 has no steady pattern.

## Robustness check: F60 instead of F20
| signal | sample | group | n | mean net % | mean R | diff vs all [95% CI] |
|---|---|---|---|---|---|---|
| HIGH250 | IS | accumulating | 62 | -0.44 | -0.01 | -1.99 [-9.26, +4.15] |
| HIGH250 | IS | distributing | 9 | -5.21 | -0.52 | -6.76 [-14.47, +1.09] |
| HIGH250 | OOS | accumulating | 41 | -2.44 | -0.13 | -2.66 [-9.91, +2.77] |
| HIGH250 | OOS | distributing | 9 | -5.72 | -0.49 | -5.94 [-15.53, +2.45] |
| HIGH60B | IS | accumulating | 46 | +3.23 | +0.27 | -0.05 [-5.08, +6.27] |
| HIGH60B | IS | distributing | 41 | -0.37 | +0.02 | -3.66 [-6.94, -0.48] |
| HIGH60B | OOS | accumulating | 59 | -1.18 | -0.26 | -3.11 [-9.03, +2.48] |
| HIGH60B | OOS | distributing | 34 | -2.91 | -0.16 | -4.84 [-14.59, +4.93] |

With F60 the accumulating group is below "all" in out of sample for both signals, so the HIGH60B accumulating pass does not
survive the declared robustness check. HIGH60B avoid-distribution passes the rule with F60 (n = 41 and 34, both
differences negative, out-of-sample midpoint -4.9). HIGH250 fails both rules with F60.

## Confound check: large stocks versus small stocks
Foreigners hold large stocks. Split each signal day's liquid universe at the median of 20-session median traded value. The
signal trades split evenly (HIGH250 50% top; HIGH60B 42% top). Mean F20 is higher in the top half (HIGH250 +0.078 vs
+0.049; HIGH60B +0.053 vs +0.023), so the foreign group is partly a size group.

Accumulating group versus all trades of the same half, mean net %, diff in pp [95% CI]:

| signal | half | IS acc / all (n acc) | OOS acc / all (n acc) | OOS diff [95% CI] | filter rule |
|---|---|---|---|---|---|
| HIGH250 | top | -0.92 / +0.69 (47) | +8.99 / +3.81 (42) | +5.18 [-0.47, +13.42] | fails |
| HIGH250 | bottom | -2.10 / +2.36 (40) | -5.20 / -3.77 (23) | -1.43 [-8.92, +7.09] | fails |
| HIGH60B | top | +1.91 / +1.42 (38) | +6.91 / +0.09 (55) | +6.82 [+3.18, +10.49] | passes |
| HIGH60B | bottom | +6.15 / +4.55 (46) | -3.31 / +3.30 (44) | -6.62 [-16.95, +2.82] | fails |

Distributing group: under 30 trades in every half and sample (HIGH250 2 to 5; HIGH60B 10 to 13, and 23 in the bottom half
out of sample), so the avoid rule fails in every half.

Does the foreign effect survive inside each half? Only in the top half of HIGH60B (out of sample +6.82 pp, the one interval
that excludes zero; in sample +0.49 pp with interval -3.11 to +6.62). In the bottom half the effect points the other way
(-6.62 pp out of sample). For HIGH250 the top half looks good out of sample but the in-sample sign is negative. So the
only visible effect lives in large stocks and may be a large-stock effect, not a foreign one. The test cannot tell the two
apart: foreign share is higher in large stocks, and a trade in a large stock with high F20 is the foreign view itself.

## What it does not show
- Five years only (about 3.5 years of signals, because HIGH250 needs 250 sessions of history). One out-of-sample regime:
  2025-06 to 2026-11, which had a strong 2025 and a bad 2026. Both signals made +9% to +11% in 2025 and -10% in 2026.
- Liquid stocks only. Nothing here applies to the illiquid tail.
- Few independent events. HIGH60B needs breadth above 50%, so its trades pile up in a few stretches. Intervals clustered
  by entry month are wide for that reason.
- Many comparisons: 2 signals x 2 rules x 2 foreign windows x 3 size cuts, each with intervals. With dozens of intervals,
  one thin pass is what chance would give. The one pass (HIGH60B accumulating,
  F20) has an out-of-sample gain of +0.44 pp with an interval of -5.55 to +6.37.
- Tick size, daily price limits and lot size are not modelled. The 0.6% cost is a flat assumption.
- The foreign figure is a proxy: net shares x unadjusted close, not true net rupiah, and not tied to any named foreign
  holder. Foreign flow also includes index and passive trades.
- Distributing counts are too small for a verdict on the avoid rule: 6 to 33 trades per sample.

## What to build
Nothing yet. If Rassam wants to forward-test the single pass, the line for the HIGH60B-style entry in a strategy file
would be:

```
foreign_net(20) >= 0.05
```

Do not ship it as an edge. The out-of-sample gain is +0.44 pp with an interval that spans zero by a wide margin, it fails
the F60 check, and it fails in the bottom half of the universe. The stronger-looking signal is on the other side (avoid
stocks with `foreign_net(20) <= -0.05`), but it lacks the 30 in-sample trades the rule needs. Re-run after another year of data.

See also [[IDX Foreign Accumulation]], [[Market Breadth]], [[2026-11-26 Four new IDX ideas, event study]].
