---
type: strategy
status: backtesting
market: idx
symbols: [IDX:BBCA, IDX:BBRI, IDX:BMRI, IDX:TLKM, IDX:ASII]
timeframe: 1d
yaml: strategies/idx-calm-uptrend-v2.yaml
tags: [strategy, trend, idx]
source: claude
updated: 2026-11-26
---
# IDX Calm Uptrend

Built 2026-11-25 because Rassam asked for market-specific strategies (IDX, NASDAQ, crypto) in the Strategy Tester. Concepts: [[Volatility Estimators]], [[Quant]].
Strategy Tester: grouped under IDX stocks. Run it from the IDX stocks tab.

## Hypothesis
A large-cap IDX stock in a steady uptrend keeps rising for weeks. The best entry is a pullback to the 20-day average
when volatility is low. The vault measured two "avoid" signals on IDX: high ATR and price far above the 20-day average
did worse ([[2026-11-24 IDX Brief day-by-day]]). This rule avoids both. It holds until the trend breaks, so it trades
rarely and pays the IDX round-trip cost less often.

## Market fit
IDX only. The vault measured a real round trip at about 1.3% (fees 0.4% plus one 0.44% tick each way), so any rule that
turns over fast loses to cost. Five to forty session swing ideas (breakouts, pullbacks, momentum) all lost after fees. A
long hold with few trades is the only shape that has a chance here. A US rule with the same logic would not need this
filter, because US costs are close to zero.

## Rules (signal on bar close, fill at next open)
- Long: `ma50 > ma200` and close above `ma50` (uptrend), close crosses above `sma(close,20)`, `pct_rank(atr_pct,250) < 50`
  (ATR in the calmer half of its past year), and close no more than 3% above the 20-day average.
- Score only (does not gate): CMF 20 above 0.
- Exit: close below the 50-day average, 3 ATR(14) stop, or a 60-session time stop. Long only.
- Tunable: `atr_rank_max` (40–60), `stretch_max` (2–4%).

## Result
Strategy Tester, IDX stocks tab, swing mode. LQ45 (45 stocks, today's members), daily bars from 2018-01-01, long only.
Out-of-sample is the last 30% of bars. Measured 2026-11-25. Costs: buy 0.15%, sell 0.25%, plus 10 bps slippage. Tick size
is not modelled, so these results lean optimistic.

| Sample | Trades | Exp R | PF | Win % | Median stock exp R |
|---|---|---|---|---|---|
| In-sample (all stocks pooled) | 363 | n/a | n/a | n/a | -0.114 |
| Out-of-sample (pooled) | 101 | +0.07 | 1.19 | 17.8 | -0.215 |

45 stocks tested. 30 had out-of-sample trades. 12 of those 30 were positive. Gates: 0.15R and PF 1.3.

Report: [[2026-11-24 IDX Calm Uptrend IDX LQ45 swing]].

## Lesson
No edge. The pooled out-of-sample result is positive but below both gates. The median stock loses, so a few big winners
carry the pool. With the real tick cost in, the result is likely negative. A win rate of 17.8% means the rule needs big
winners to pay for many small losses.

## Next
Rerun after tick size is modelled. Do not tune `atr_rank_max` or `stretch_max` on a pool that is below the gates.

## v2 (2026-11-26): at least 3 of 6 strength checks, kept beside v1 (D-075)
- 2026-11-26 · v2 · one change: five checks join the CMF one and at least 3 of the 6 must hold (`min_score` 0 → 3).
  Rules and exits are v1's. Asked by Rassam: drop trades with only 1-2 confluences matched and lift the grade.
- Picked in-sample only (1,403 trades of batch `1db5ebd8c189`, rebuilt with entry-bar features): 20%+ above the 200-day
  +0.42R vs +0.03R; 120-day gain over 30% +0.41R vs +0.03R; 200-day up 3.5% in 20 sessions +0.37R vs +0.05R; Bollinger
  width off its lowest quarter +0.33R vs +0.06R; up 1.6%+ on the day +0.24R vs -0.02R; CMF above 0 +0.26R vs +0.08R.
- v1 was archived, then restored the same day: Rassam's main concern is the return, and v1's pooled return is higher.
  v1 stays the main file; v2 (`strategies/idx-calm-uptrend-v2.yaml`) is the lower-drawdown variant. Method and the other strategies: [[2026-11-26 IDX strategy refit, confluence floor]].

| Version | Job | OOS trades | Win % | Exp R (OOS / IS) | PF | Pooled DD | Pooled return | MC median | Demo account | 2x costs R | Gates | Grade |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v1 | `1db5ebd8c189` | 714 | 19.3 | 0.128 / 0.161 | 1.37 | 29.7% | +116.9% | +110.8% | +21.4% | 0.079 | 4/6 | D |
| v2 | `45f6ed64038e` | 291 | 19.2 | 0.170 / 0.374 | 1.48 | 22.0% | +52.2% | +49.9% | +39.0% | 0.255 | 5/6 | C |

All IDX (838 stocks), swing, 1d, from 2018-01-01, junk filter on, OOS = last 30% of each stock.

What we learned (v2):
- Better per trade and shallower, not more often right: expectancy and drawdown improved, the win rate stayed at 19%.
- The pooled return and the Monte Carlo median fell by more than half because 423 small-winner trades are gone. On one
  account with the risk limits the return rose, since v1 could never hold all its trades at once.
- v2 fails OOS/IS (0.45): its in-sample figure is inflated by the selection. It is a candidate chosen after two
  out-of-sample looks (this set, and the shared 5-check set at +0.27R on 175 trades in a filter estimate).
- Still one year: 2025 +0.51R, 2024 +0.08R, 2026 -0.22R. 23% of stocks positive, median stock -0.30R: capped at C.
- Do not trade it yet. Next: a forward test; tick size is not modelled.

**2026-11-26, later (D-076):** Rassam made the rule exact: the gain that must not fall is the demo account's (one
Rp 100 M account under `config/risk.yaml`). On that account v2 made +39.0% against v1's +21.4% with the same 8.6%
drawdown, so v2 is the main file again and v1 is back in the Tester archive.

## v3 (2026-11-27): only stocks up more than 26.9% over a year (D-084)
v3 = v2 plus ONE rule, `roc(close, 252) > 26.9` (in-sample tercile cut; [[2026-11-27 Quant anomalies on IDX]]). Real
All IDX batch `8c423e15d574`, junk filter on: 213 out-of-sample trades at +0.32R (v2: 291 at +0.17R), all six gates
pass (v2: 5 of 6), demo account +54.6% with a 6.5% drawdown (v2: +39.0%, 8.6%). Grade C, score 70.3 (v2 49.2), capped
by the share of winning stocks (38 of 140). v2 is archived in the Tester (restorable). The filter was picked after an
out-of-sample look, so this run is a further look; a forward test decides.

## Round 6: long window and a clean holdout (2026-11-28)
Source: [[2026-11-28 IDX strategies round 6, long window]]. Design set = entries 2018-2026, holdout = entries 2009-2017 (never used for tuning).

**v4** (`strategies/idx-calm-uptrend-v4.yaml`) = v3 without the 60-session cap (126 sessions, soft exit from 105). Why:
v3's 52 design trades cut at 60 sessions averaged +7.15R (+84%), while its 709 close-below-50-day exits averaged -0.07R.

| Version | Design trades | Design exp | Design demo | Holdout trades | Holdout exp | Win % | Holdout demo (DD) | Holdout grade | App grade |
|---|---|---|---|---|---|---|---|---|---|
| v3 | 796 | +0.354R | +276% | 570 | +0.340R | 32.8 | +128% (10.3%) | D | C |
| v4 | 783 | +0.403R | +286% | 554 | +0.376R | 32.9 | +154% (9.4%) | C | C |

v4 is better on both sets and on 2015-2017 alone (+0.18R vs +0.13R). Recommended to replace v3 (Rassam's call; v3 is
left unchanged). A 52-Week-style trailing exit was also tried on the design set (demo +226%): not kept.

## v5: a buy stop above the signal bar's high (2026-12-05, round 8)
`strategies/idx-calm-uptrend-v5.yaml` = v4 with one change: a buy stop one tick above the signal bar's high, live for
2 sessions, instead of the next open. Evidence: [[2026-12-05 Strategies round 8, new sources and structure]],
section 5.
- **Design (2018-2026):** account +422% against +276%, drawdown 12.8% against 13.9%, 514 trades against 782, win
  rate 24.9% against 22.1%, +0.571R against +0.405R. With one extra tick on every fill it falls to +363%, just under
  v4's 75th percentile (+366%).
- **Holdout, one look, 2015-2017:** account +38.5% against +29.0%, win rate 30.1% against 23.9%, +0.321R against
  +0.169R, 113 trades against 159, drawdown 3.3% against 5.3%.
- **Official batch, 2009-2026** (job `620c46fade26`): 235 out-of-sample trades, +0.461R, PF 2.25, win rate 24.3%,
  6 of 6 gates, demo +106.4% with a 7.6% drawdown (v4: +83.3%, 11.0%), app grade C (77.9) against C (65.5). Still C:
  it does not pass the "carried by a few stocks" tests, as v4 does not.
- **Status:** `backtesting`.

### In the live scan since 2026-12-05 (D-165)

- The live scan and the paper broker now place v5's buy stop, so v5 is scanned beside v4. Both stay `backtesting`:
  the switch Rassam approved named only the 52-Week High Hold pair. Which Calm version keeps running is his call.

## v4 retired (2026-12-06, D-171)
Rassam: "retire worse strategies". v4 is out of the live scans as superseded by v5, the same rules entered on a buy
stop: 2015-17 holdout, median demo account +38.5% against +29.0%, drawdown 3.3% against 5.3%. Not a failure; its YAML
and results stay.

## Round 12 (2026-12-10): no rule change
Measured in [[2026-12-10 IDX strategies round 12]] (tables: [[2026-12-10 IDX round 12 meta-labeling, exits and new families]]).
- **Managed exits** (entries 2018-2026, beside the plain version): none kept. A third off at +1R with break-even raises
  the win rate from 24.8% to 37.3% (break-even 23.1%) but cuts the trade from +0.562R to +0.304R and
  the demo account from 567.56% to 208.15%. A 20-session soft time stop: 33.0% wins, +0.271R, demo 242.39%.
- **One IDX tick of slippage a side** instead of 10 bps (median tick 53.1 bps of price), entries 2018-2026:
  +0.563R becomes +0.476R, win 24.9% becomes 22.9%, demo 567.94% becomes
  433.07%; whole-window gates still pass with ticks. Only stocks the live scan lists (Rp 1 bn a day):
  466 trades, +0.465R with ticks.
- **Meta-model filter** (walk-forward 2013-2026, failed overall): here +0.452R on 712 trades against
  +0.361R on the 275 it would take; demo 823.6% against 145.99%. Not wired.
- **Entries in 2026** (closed by 2026-11-27): 58 trades, 12.1% wins, -0.320R a trade.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m edgewise concepts`).
- `strategies/idx-calm-uptrend-v3.yaml`: [[Time-Series Momentum]]
- `strategies/idx-calm-uptrend-v4.yaml`: [[Time-Series Momentum]]
- `strategies/idx-calm-uptrend-v5.yaml`: [[Time-Series Momentum]]
