<!-- Saved by the lead from W1's hand-back, 2026-12-11 (the subagent could not write this file). -->

# W1 report: frozen replay of the 8 IDX hourly v3 strategies, and why the live scan fires nothing

`report.md` was NOT saved: the harness refused a report file from a subagent, so this message is the report. Prereg: `scripts/research/idx_round13/w1_replay/PREREG.md`. Full tables: `scripts/research/idx_round13/w1_replay/tables.md`. Code state: HEAD c0db49c plus the 133 uncommitted files as on disk.

## 1. Novelty
The v3 notes (D-079) tested only the design window (Yahoo hourly 2024-12 to 2026-11, All IDX, junk filter, last 30% as OOS): 4 to 205 OOS trades per strategy, grade C (vwap, ORB, gap-down, pdh) or D (the rest), no forward-test close. Nobody ran the specs on bars before 2024-12, and no vault note mentions the Kaggle set.

## 2. What ran
- Eight frozen YAMLs through the official `engine.run` on the batch's per-stock intraday spec: buy 0.15%, sell 0.25%, one tick of slippage a fill, lot 100, hard cap 15 sessions, soft stop 5. Run at 1x and 2x costs.
- The only addition is a universe mask on `long_entry`, set by patching the engine module's `build_signals` name inside my process. `src/` is untouched. A masked run matched the unpatched engine on 9 stock-strategy pairs with gap 0.
- REPLAY: 2020-04-16 to 2023-01-06, Kaggle hourly, 6-bar day. DESIGN: 2024-12-03 to 2026-11-27, the app cache, 7-bar day. Rates run from session 60 of each window.
- **Universe A (all verdicts)** = the live rule rebuilt point-in-time: top 60 by 20-session median traded value, read the session before.
  - Value is summed from each window's own hourly bars. It undercounts real value by about 0.72x because the 09:00 bar has volume 0.
  - Overlap with the Brief's real `value20` top 60: 56 of 60 in the design window, 54 of 60 in the replay era.
  - Universe B = every stock above a Rp 5 bn floor (median 149 stocks a day in replay, 165 in design).
- Cleaning: split-jump spans dropped (0 trades in A), ARA-locked entries dropped (0).
  - 23 ARB-locked exits (replay, A) were moved to the next unlocked open, net -8.6R over 1,422 trades.
  - ARB 7% with ARA 35/25/20% held over the whole replay window (BEI SK Kep-00023/BEI/03-2020; ARB went to 15% only on 2023-06-05).
- Inputs: the `breadth(20|50)` table exists for 2020-23 (451+ stocks, built from today's listing, so it leans high). No spec reads hourly IHSG, sectors or foreign flow. Nothing was dropped.

## 3. Numbers, universe A
Columns: trades, per year, win%, break-even win%, mean R, net % per trade, share of trades >= +3% net, PF, demo account return / max drawdown % (1% risk, Rp 100 m), bootstrap p5 of mean R (resampling entry days), mean R without best 5% of stocks, mean R at 2x costs.

REPLAY (2.47 y)
| strategy | n | /yr | win | BE | R | net% | >=3% | PF | demo | p5 | no5% | 2x | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abcd-reversal | 25 | 10 | 16.0 | 15.2 | +0.023 | +0.08 | 12 | 1.06 | +0.5/-5.2 | -0.41 | -0.37 | -0.19 | FAILS |
| gap-down-reversal | 105 | 43 | 39.0 | 59.2 | -0.359 | -3.02 | 23 | 0.44 | -23.8/-27.2 | -0.55 | -0.47 | -0.52 | FAILS |
| opening-range-break | 141 | 57 | 28.4 | 40.1 | -0.280 | -1.23 | 18 | 0.59 | -10.0/-21.1 | -0.50 | -0.49 | -0.56 | FAILS |
| prior-day-high-break | 121 | 49 | 30.6 | 41.8 | -0.282 | -0.91 | 17 | 0.61 | -8.8/-15.1 | -0.53 | -0.46 | -0.52 | FAILS |
| rsi2-snapback | 367 | 148 | 28.9 | 43.3 | -0.318 | -1.94 | 15 | 0.53 | -33.5/-37.0 | -0.46 | -0.41 | -0.55 | FAILS |
| squeeze-release | 75 | 30 | 34.7 | 32.2 | +0.075 | +0.37 | 29 | 1.12 | +15.1/-10.8 | -0.37 | -0.16 | -0.17 | FAILS |
| sweep-reclaim | 188 | 76 | 28.7 | 34.8 | -0.143 | -0.57 | 20 | 0.76 | -12.8/-17.3 | -0.41 | -0.29 | -0.37 | FAILS |
| vwap-reclaim | 400 | 162 | 32.2 | 41.1 | -0.198 | -0.72 | 21 | 0.68 | -30.0/-30.0 | -0.35 | -0.32 | -0.45 | FAILS |

DESIGN window, same code path (reference; the rules were tuned here)
| strategy | n | /yr | win | BE | R | net% | >=3% | PF | demo | p5 | no5% | 2x |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abcd-reversal | 24 | 14 | 20.8 | 13.0 | +0.235 | +0.69 | 12 | 1.76 | +3.9/-3.8 | -0.24 | -0.02 | -0.00 |
| gap-down-reversal | 56 | 32 | 51.8 | 47.6 | +0.074 | +0.16 | 32 | 1.18 | +2.7/-9.9 | -0.21 | -0.09 | -0.09 |
| opening-range-break | 125 | 72 | 45.6 | 32.7 | +0.375 | +1.88 | 34 | 1.72 | +22.7/-6.1 | -0.01 | +0.04 | +0.14 |
| prior-day-high-break | 86 | 50 | 25.6 | 34.0 | -0.248 | -0.99 | 19 | 0.67 | -10.0/-17.5 | -0.53 | -0.51 | -0.47 |
| rsi2-snapback | 302 | 175 | 35.1 | 38.2 | -0.070 | -0.18 | 22 | 0.87 | -6.9/-16.3 | -0.22 | -0.23 | -0.30 |
| squeeze-release | 83 | 48 | 36.1 | 26.9 | +0.354 | +1.87 | 29 | 1.54 | +25.6/-8.5 | -0.14 | -0.12 | +0.10 |
| sweep-reclaim | 182 | 105 | 31.3 | 27.2 | +0.104 | +0.79 | 22 | 1.22 | +13.0/-17.6 | -0.11 | -0.13 | -0.12 |
| vwap-reclaim | 411 | 238 | 32.8 | 31.8 | +0.027 | +0.19 | 22 | 1.05 | +2.9/-16.9 | -0.12 | -0.13 | -0.19 |

- **Verdict: all 8 FAIL on the replay.** The HOLDS rule needs mean R > 0, p5 > 0, PF >= 1.3 and positive at 2x costs.
  - Only abcd (25 trades) and squeeze (75 trades) have a positive replay mean R. Both fail p5, PF and 2x.
  - None clears the same rule on its own design window; the closest is ORB with p5 -0.014.
  - No strategy has a target (3 ATR stop plus an exit rule), so there is no planned R:R.
- **By entry year (replay mean R):** every strategy is negative in 2021 and 2022. ORB +0.09 / -0.48 / -0.31 (2020 / 2021 / 2022), rsi2 -0.21 / -0.32 / -0.46, vwap +0.05 / -0.24 / -0.55.
- **Breadth gate:** `breadth(50) > 0.5` was open on 43% / 37% / 13% of sessions in 2020 / 2021 / 2022 (design: 56% in 2025, 30% in 2026).
- **Universe B:** every strategy is negative on the replay (mean R -0.11 to -0.38, PF 0.43 to 0.84). On the design window B is positive for ORB (+0.46R, PF 1.86, p5 +0.19, 2x +0.19), vwap +0.11, squeeze +0.18, sweep +0.08; pdh-break is -0.18.
- **Controls** (only abcd and squeeze had replay mean R > 0; 100 seeds):
  - squeeze: real +0.075 against same-stock regime-random -0.127 (5th-95th -0.31 to +0.12; 15% of seeds >= real) and same-timestamp-other-stock -0.205 (4%).
  - abcd: real +0.023 against -0.147 (24%) and -0.448 (0%).
  - Both beat the controls only by a margin inside the noise of 25 and 75 trades.
- **Clock diagnostic (not a verdict):** rescaling every bar window by 6/7 leaves all 8 FAIL (abcd +0.158R, squeeze +0.164R, p5 below 0; the rest -0.13 to -0.38).

## 3a. Session clock (A.2)
- `hour('Asia/Jakarta')` (>=10, ==10, 10..11) behaves the same under both clocks. The replay 11:00 bar holds 30 minutes of trading, the live one 60.
- `avwap('D')` and `day_high('Asia/Jakarta')` reset per Jakarta day, same. `pdh/pdl/pdc()` use a UTC-day resample, same, and are buggy (see section 4). `breadth(n)` is a clock-free daily table read at the session before.
- Everything else is a bar count: `abcd`, `squeeze`, `bb_upper`, `macd_hist`, `adx`, `rsi`, `rvol`, `pct_rank`, `efficiency`, `roc`, `ema`, `sma`, `atr`, `prev`.
  - 35 / 70 / 140 / 350 bars span 5 / 10 / 20 / 50 sessions at 7 bars a day but 5.8 / 11.7 / 23 / 58 at 6.
  - `sma(close*volume,140)*7` overstates daily value by 7/6 on the replay clock (Rp 12 bn acts as 10.3 bn).
  - The closing bar is flat on 79% of replay bars (15:00) and 99.8% of live bars (16:00); it sits inside every window in both.
- Worked days, one per family, with independent hand recomputation, all True (`data/results/research/idx_round13/w1_replay/worked_days.txt`):
  - vwap (BRIS 2020-11-13: resets daily, 09:00 vwap NaN)
  - prior-day high and low (MNCN, SMGR)
  - or_high (INDY)
  - gap (ELSA: -2.715% by hand equals the DSL)
  - RSI(2) (PTPP) and Bollinger (ANTM)

## 4. Part B: why the scan fires nothing
Source: app cache, universe A, last 30 sessions 2026-10-19 to 2026-11-27, 12,244 bars a strategy.
- **The blocker is `breadth(50) > 0.5`: true on 0.0% of bars.** The share of stocks above their 50-day average was 5 to 18% in that span and 20 to 27% on Nov 30 to Dec 10. It was last above 0.5 on 2026-09-24 and above 0.4 on 2026-10-06.
- **Bars where every other condition held, by strategy:**
| strategy | cache, 10-19 to 11-27 | fresh bars, Nov 30 to Dec 10 |
|---|---|---|
| abcd | 2 | 2 |
| gap-down (gate 0.4) | 4 | 1 |
| ORB | 27 | 14 |
| pdh-break | 33 | 7 |
| rsi2 | 28 | 49 |
| squeeze | 8 | 5 |
| sweep | 25 | 18 |
| vwap | 94 | 59 |
- The fresh-bar column is read-only Yahoo hourly bars for the Brief's live top 60: 3,720 bars a strategy, 0 signals.
- The confluence score >= 3 passes only 13% of bars (24% in December). `breadth(20) < 0.65` is not binding (100%; 89% in December). The other conditions pass 2 to 100%.
- Signals per week from 2026-10 are 0 for all 8. Design-window signals by month are also 0 for 2024-12..2025-04, 2026-02..2026-06 and 2026-10 on, because the gate is shut.
- Design-window signal totals: abcd 30, gap-down 58, ORB 169, pdh 98, rsi2 798, squeeze 86, sweep 262, vwap 796.
- The scan's 90-day window is not a blocker: 900 stock-days re-evaluated on 90-day frames gave 0 entry differences and 891 identical condition vectors.
- **BUG CANDIDATES** (evidence in `quirks.json`):
  1. `ta/library.py prior_period()` resamples by UTC calendar day then shifts one row, so pdh/pdl/pdc are NaN on every Monday and after holidays: 24% of design bars, 23% of replay. It hits prior-day-high-break, sweep-reclaim and gap-down.
     - Diagnostic only, using the previous trading session instead: signals rise +28% to +98%.
     - Design mean R: pdh -0.254 -> +0.081, sweep +0.100 -> +0.153, gap-down +0.078 -> -0.108. Replay stays negative: -0.282 -> -0.165, -0.138 -> -0.151, -0.337 -> -0.199.
  2. `avwap('D')` is NaN at the 09:00 bar when its volume is 0, so `prev(close,1) < prev(vw,1)` is false at 10:00 on 88% of live days (41% in replay). vwap-reclaim cannot fire on the 10:00 bar.
- No condition is impossible by data quirk; each is true somewhere in the 30 sessions except the breadth gate.

## 5. Not tested
Variants or repairs, other markets, a 7-bar clock on 2020-23 (no such bars exist), the minute bars, dividend-adjusted P&L, and trades on delisted names absent from the Kaggle set.

## 6. Deviations from the prereg
1. Exits on ARB-locked bars were moved to the next unlocked open; the prereg said count only, but the brief's no-fill rule needed it.
2. Added and outside any verdict: the 6/7 clock diagnostic, the `prior_period` diagnostic, the Yahoo read for Nov 30 to Dec 10, the 90-day fidelity check.
3. Controls drop jump spans but not lock or exit shifts (0 and about 1% of trades).
4. The December extension uses the Brief's real top 60 list, not the point-in-time list.

## 7. Files
`scripts/research/idx_round13/w1_replay/`: PREREG.md, tables.md, w1_common.py, run_trades.py, analyze.py, controls.py, part_b.py, part_b_live.py, diag_quirks.py, worked_days.py, make_scaled.py, make_tables.py, scaled_specs/.
`data/results/research/idx_round13/w1_replay/`: metrics.json, metrics_scaled.json, trades_{replay,design}[_scaled].pkl, universe.pkl, controls_*.json, partb.json, partb_live.json, quirks.json, worked_days.txt, live_bars/.
