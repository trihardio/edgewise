---
type: research
status: draft
market: idx
tags: [research, idx, scorecard, drawdown, execution]
source: claude
updated: 2026-12-04
---
# Scorecard of the five average-down plans (2026-12-04)
Rassam gave five CreepyStocks plans on 2026-12-04: "Rencana average down" (cut-off 19 Oct 2026), "Tahap 2" (20 Oct),
"Tahap 3" (23 Oct), "Tahap 4" (2 Nov) and "Momentum Plan 1 dan 2" (18 Oct, index only). They hold 27 stock plans on
26 stocks (OBMD twice). The method is in [[Averaging Down]]. House practice (D-077): score a reference's calls before
copying its form.

Code: `scripts/research/avgdown_scorecard.py` (every plan's stages, cancel level and status are in `PLANS`).
Output: `data/results/avgdown_scorecard.txt` and `.json`. Prices to 2026-12-03, IHSG 5,413.14. The trigger reader is
the one the `avgdown` command uses (`edgewise.portfolio.average_down.fires`).

## Verdict
- **The plans lost on the money they put in: -7.4% a plan** (14 of 27 fired, 4 won, 7 were cancelled on a close under
  their level). Over the same weeks the IHSG rose 2.5% to 8.3% from the plans' dates, except Tahap 3 (-0.5%).
- **The staging did its job: -0.5% of the whole add budget.** The stages were small (10-20% first), so little money was
  in when the cancels came.
- **Waiting for the trigger did not beat adding at once on the same 14 names** (-7.4% against -1.4%), because the
  trigger was bought higher and the cancel level stayed far below: a cancelled stage lost 7% to 23%. On all 27
  names the blind add lost 5.4% and was cut 17 times. On the 13 names whose trigger never fired, blind lost about
  9.7%: **the triggers' value was keeping money out of the names that kept falling.**
- **The desk's own ranking did not help:** its 8 "ready / priority" plans lost 8.9% (2 wins, 4 cancelled).
- Six weeks, one market episode, 9 distinct first-fill days: this is a record, not a test. The 2009-2026 test is
  [[2026-12-04 Averaging down on IDX]].

## How the plans were read (fixed before the run)
- A stage is bought at the close of the session its trigger fires; each stage needs the one before it, in a later
  session. "Above L" = close above L (a zone uses its top). "Reclaim" = a close above L, then the next close holds.
  "Retest" = a session that trades into the zone, closes at or above its low and not below its open.
- A close under the cancel level after the first fill sells every stage at that close. Otherwise stages are marked
  at the last close. Costs 0.3% a side. Prices on the share basis of the plan's date.
- BLIND = the whole budget at the next open, same cancel rule. GATED = a stage also needs the IHSG at or above the
  plan's gate that session; it moved a few fills and left the mean at -7.4%.
- Not readable from bars, so not applied: Bandar Volume, accumulation/distribution, "spread is fair", "do not chase a
  stretched candle" (the plans give no number for it). PGEO's first stage filled at 1,000 against a level of 840 for
  that reason; a real desk would likely have skipped it.

## By group (net % on the money put in, equal weight)
| Plans | n | Fired | Won | Cancelled | Plan | On the whole budget | Blind, all | Blind, same names | Price since the plan date |
|---|---|---|---|---|---|---|---|---|---|
| All | 27 | 14 | 4 | 7 | -7.4% | -0.5% | -5.4% | -1.4% | -0.7% |
| Ready / priority | 8 | 8 | 2 | 4 | -8.9% | -1.4% | -1.8% | -1.8% | -1.5% |
| Waiting / near trigger / small starter | 12 | 4 | 1 | 2 | -4.4% | -0.2% | -7.8% | -3.2% | +0.9% |
| No add / watchlist | 7 | 2 | 1 | 1 | -7.5% | -0.1% | -5.3% | +4.0% | -2.8% |

Winners: BBNI +9.3% (three stages 3,220 / 3,250 / 3,410, last 3,620), INOV +8.9%, ALII +3.9%, ADRO +2.2%.
Worst: BRPT -23.0% (filled 1,485, cancelled 29 Oct, now 760), RAJA -19.3%, SSIA -17.2%, AMMN -17.0%.

## Where the plans stand on 2026-12-03
- **16 of the 26 stocks have closed under their cancel level at least once since their plan date.** Six are under it
  now: BRPT (-38% under), BRMS (-21%), PTRO (-15%), JARR, JELI, OBMD.
- **No stage fires on the last bar.** Thirteen plans wait for a trigger; BBNI and ADRO are fully filled.
- An add at the last close meets a 2:1 reward:risk against its own cancel level on five names only (TUGU, INET,
  ADRO, and ATAP and SSIA whose plans were already cancelled), and none of the five has a fired trigger.
- BBNI's last close (3,620) is above the plan's 3,601 zone: the plan's own rule there is to trim.

## Limits
- 14 fills in one six-week window after a crash (IHSG 5,943 on 14 Oct to 4,997 on 19 Oct). No interval is given
  because none would mean anything at this size.
- The trigger readings are mine. The plans give words, not code.
- Rassam's own fills, sizes and cost basis are not in the repo, so nothing here is his result.

Related: [[Averaging Down]] · [[2026-12-04 Averaging down on IDX]] · [[Scale-In and Stop on Close]] ·
[[2026-11-26 Scorecard of the reference reports' calls]]
