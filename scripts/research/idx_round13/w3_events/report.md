<!-- Saved by the lead from W3's hand-back, 2026-12-11 (the subagent could not write this file). -->

Round 13 W3: IDX short-hold event families (daily bars), hand-back

**Verdict: nothing passed. I ran 17 pre-registered cells in 5 families. One finalist (F3-M1, MSCI buy-flow drift) got one holdout look and failed it. No rule here is ready for a strategy file.**

I could not save this hand-back as `report.md`: the harness refuses report files from subagents. Please save this text as `scripts/research/idx_round13/w3_events/report.md`.

## 1. What earlier notes already tested

| Menu item | Earlier test, verdict, windows | What W3 did |
|---|---|---|
| Index rebalances | Round 8 scout: LQ45 additions dropped ("gain on the first day, 3-6 a year"); MSCI dropped as "no free history". Round 12: not run (same reason). | **F3, with new data:** MSCI public review lists 2015-2026, 96 PDFs, free from msci.com |
| Market capitulation | 11-26 "washout recovery" failed (breadth turning up from under 20%, momentum leaders, up to 60 sessions; 2021-11 to 2026-11). Stock-level losers keep losing (11-27). Pump round 1 I2 (bounce after a dump) failed. | **F1:** the IHSG drop day itself, top 20 liquid names, 3-5 sessions |
| Limit-lock events | I7 (11-28) was declared but never run. Round 8 dropped ARA hits. Pump round 1 I1 (ignition ride, ARA-like) failed. | **F2:** rebound after an ARB lock in liquid stocks, pumps excluded. ARA continuation not rerun (covered by I1). |
| Turn of month, weekday | Failed (11-27, 2016-06 to 2026-11, both halves) | Not rerun |
| Pre-holiday, Lebaran | Round 8 scout dropped Ramadan; no numbers | **F4** |
| Overnight vs intraday | Listed as "not tested" (11-27) | **F5** (descriptive) |
| Dividend run-up, earnings drift, tender offers | Round 8 (+1.6% in 10 sessions, too small); round 12 N2 failed; round 9 (median +1.6%) | Not rerun |
| Foreign net-buy shocks | Data only from 2021-11; both halves already read in the 11-26 notes | Not rerun (no unspent window) |
| One-session holds | 11-26 Finding 3: no signal clears +0.4% after one session | Respected |

## 2. What I ran

- **Pre-registration:** `scripts/research/idx_round13/w3_events/PREREG.md`, written before any return was read. Only bar sanity, event counts and the engine reconcile were read first.
- **Windows (by entry date):** design 2015-2019, validation 2020-2022, holdout 2023-01-01 to 2026-11-27. At most 3 finalists, one holdout look each, enforced in code (`holdout.lock`).
- **Bars:** the round 12 panel (830 stocks, Yahoo, adjusted).
- **Bar sanity:** open = close on 79-98% of liquid bars in 2009-12 and 10-14% from 2015. No zero opens, no >50% jumps.
- **Universe:** the live scan's Rp 5 bn 20-day value floor plus the batch's clean and pump rules.
- **Costs:** the brief's costs, plus a lower-limit (ARB) rule on every sell: no fill on a locked bar.
- **ARB limit regimes, by date:** symmetric before 2015-08-25 (assumed); 10% from 2015-08-25; symmetric from 2017-01-03; 10% from 2020-03-10; 7% from 2020-03-13; 15% from 2023-06-05; symmetric from 2023-09-04; 15% from 2025-04-08; 7% from 2026-10-19.
- **Simulator vs engine:** 1,289 trades matched `engine.run` (mean |ΔR| 0.00003, max 0.010). 12 trades only in my simulator: 8 in the engine's January 2015 ATR warm-up, the rest float ties at exactly -4.00%.
- **Controls, both:** (a) same symbol on random days; (b) same day on a random other eligible symbol.
- **Stop and risk unit:** 2.5 × ATR(14).

## 3. Results (design / validation / pooled; holdout only for the finalist)

Win rate is shown as win% beside break-even win% (BE). "p5" is the 5th percentile of a bootstrap resampled by entry day.

**F1, market washout rebound (top 20 liquid names): FAIL**
- T1-h5 (IHSG down 2.5% or more, hold 5):
  - Pooled: 472 trades, 31 entry days, +0.018R.
  - Design +0.035R, validation -0.002R.
  - Win 54.2% vs BE 52.7%, PF 1.06, p5 -0.141.
  - At 2x costs -0.124R. Mean net +0.10% a trade; 33% of trades reach +3%.
  - Controls: (a) -0.138R, (b) +0.030R.
- T2 (3-session drop of 5% or more at a 20-day low):
  - Hold 3: design +0.284R, validation -0.166R; pooled 252 trades, PF 1.23. Demo +3.0%, max drawdown -11.1%.
  - Hold 5: design +0.294R, validation -0.324R.
- T1-h3 pooled -0.028R. T3 (drop of 2σ or more) pooled -0.147R (hold 3) and -0.110R (hold 5).
- The leaders beat their own random days (controls (a) run -0.11 to -0.19R). They do not reliably beat the costs: no cell holds in both windows.

**F2, ARB-lock rebound: FAIL**
- Pooled R: L1 (buy after a locked close) -0.136R (hold 3, 2,398 trades) and -0.120R (hold 5).
- L2 (buy after the lock releases) -0.067R and -0.062R.
- L1-h3 wins 35.5% vs BE 52.2%; mean net -2.57% a trade.
- Negative under every ARB regime: 10% (n 72, -0.126R), 7% (n 2,309, -0.135R) and symmetric (n 17, -0.296R).
- Locked stocks keep falling, the same as "losers keep losing". Design has only about 80 trades: locks were rare before 2020.

**F3, MSCI flows (new data)**
- M1 (buy-flow drift: buy the next open after the announcement, sell at the effective-date close):
  - Design: 26 trades, +0.303R.
  - Validation: 31 trades, +0.476R.
  - Pooled: 57 trades, 17 review days, PF 2.62, p5 +0.093, at 2x costs +0.272R, +0.212R without its best 5% of symbols. Net +4.41% a trade, win 59.6% vs BE 36.1%. Controls +0.064R and +0.165R.
- M2 (Standard additions only): 17 trades, +0.074R.
- M3 (buy deletions at the effective close, hold 5): design -0.201R, validation +0.560R.
- **Holdout, M1 (one look): FAIL**
  - 31 trades (7.9 a year), 11 review days, -0.141R.
  - Win 38.7% vs BE 48.3%. PF 0.68, p5 -0.392.
  - At 2x costs -0.254R; -0.324R without its best 5% of symbols.
  - Controls: (a) -0.211R (beaten), (b) +0.156R (not beaten).
  - Mean net -0.91%, median -1.95%; 25.8% of trades reach +3%. Demo -3.25%, max drawdown -5.7%.
  - By year: 2023 +0.272R (8 trades), 2024 -0.277R (9), 2025 -0.288R (14). No 2026 trade passed the filters.
  - It fails on every pass criterion except beating control (a).

**F4, holiday-break run-up: FAIL**
- H1 (buy 3 sessions before the break, sell at the last close before it): 1,766 trades, -0.151R, net -1.39% a trade.
- H2 (hold through the break, sell at the first open after it): 1,608 trades, -0.147R.
- Both controls are also about -0.15 to -0.20R: costs eat any calendar effect.

**F5, overnight vs intraday (descriptive; cannot pass by design)**
- Raw (2015-2022, top 20 names): overnight +0.07 to +0.21% a night in every year; intraday -0.22 to +0.01% a day.
- Two ticks alone cost 0.78-0.89%. After costs: overnight -1.10% a trade, intraday -1.35% a trade.

**Raw-price tick check (sensitivity only, not used for selection or the pass rule):** charging ticks on the split-unadjusted price moves every cell by about +0.01R. No verdict changes.

## 4. Pass
None.

## 5. Not tested, and why
- **Suspension and UMA reopenings:** mostly illiquid stocks, and the post-dump bounce (I2) already failed.
- **Rights issues and split ex-dates:** no point-in-time announcement dates.
- **IPO first weeks:** below the liquidity floor, and round 8 measured a median of -13.9%.
- **Foreign-flow shocks:** windows spent.
- **TOM, weekday, dividend run-up, earnings drift:** spent.
- **ARA continuation:** covered by I1.
- **FTSE reviews:** not fetched.
- **LQ45, IDX30 and IDX80 rebalances:** idx.id history exists from 2019, but round 8's parsed list is broken (see below) and passive flow on these indices is small.
- **Profit-target or managed-exit variants:** none tested.
- **Delisted stocks:** missing from the data (survivorship).

## 6. Deviations
- **D1:** I named F3-M1 as the finalist with 57 pooled trades, under my own 100-trade floor. My coded rule returned no finalist. The floor contradicted the prereg's own F3 note expecting a low count. M1 passed every other check, and its rule was not changed. Logged in PREREG before the holdout run.
- **D2:** I added the raw-tick column and reran the design run. The pre-registered columns were identical.

## Issues for the lead
- `data/results/research/round8/scout-idx-events/lq45_evaluations_2018plus.csv` shows 30-34 LQ45 members instead of 45 from 2021-07 on. It likely parsed the wrong sheet, so `lq45_changes_2018plus.csv` is unreliable after 2021-07.
- `engine.Costs.slip` reads ticks on split-adjusted prices. Before a split, a stock sits one band lower than it traded (BBCA before 2021). Measured effect here: about 0.01R.
- WIKA and PTPP are missing from the app's IDX list (`universe_rows('idx_all')`) and so from the round 12 panel. I did not check why.
- `config/markets.yaml`'s ARB of 7% until 2026-12-31 matches the press reports.

## 7. Files
- **Scripts:** `scripts/research/idx_round13/w3_events/` — PREREG.md, common.py, run.py, reconcile.py, recon_spec.yaml, sanity.py, msci_fetch.py, msci_events.py, msci_alias.csv, pdftext.py, splits_fetch.py, f5_raw.py, table.py.
- **Results:** `data/results/research/idx_round13/w3_events/` — sanity.json, reconcile.json, msci_raw/ (96 PDFs), msci_events.csv, msci_names.csv, splits.json, design.json, design_v1_prereg_costs.json, trades_design(_v1).parquet, finalists.json, holdout.json, holdout.lock, trades_holdout.parquet, f5_raw.json, ihsg.pkl, stocks_5bn.pkl.

**Sources** for the ARB dates and MSCI timing: [bisnis 2015 asymmetric ARB](https://market.bisnis.com/read/20220618/7/1545148/tidak-hanya-saat-pandemi-bei-berlakukan-arb-asimetris-pada-2015), [bareksa symmetric from 2017-01-03](https://www.bareksa.com/berita/pasar-modal/2016-12-14/aturan-baru-auto-rejection-bursa-berlaku-3-januari-2017/amp), [katadata 7% from 2020-03-13](https://katadata.co.id/ekarina/finansial/5e9a421508ea4/bursa-anjlok-hari-ini-aturan-baru-auto-reject-berlaku-buat-saham-ipo), [bareksa symmetric from 2023-09-04](https://www.bareksa.com/berita/saham/2023-08-31/bei-aturan-baru-batasan-persentase-auto-rejection-simetris-berlaku-mulai-4-september-2023/amp), [cnbcindonesia 15% from 2025-04-08](https://www.cnbcindonesia.com/market/20250408084106-17-624101/bei-ubah-kebijakan-arb-ini-aturan-terbarunya), [bisnis 7% from 2026-10](https://market.bisnis.com/read/20261021/7/2014443/memahami-batas-arb-7-asimetris-alasan-bei-hingga-efek-bagi-investor), [MSCI posting time, after 23:00 CET](https://www.msci.com/downloads/documents/press-releases/media-room/MSCI_Nov_2026_IR_Pre-Ann_PR_Doc.pdf).

**Limits:** the symmetric ARB before 2015-08-25 is assumed, not checked against the rule text. Band edges come from adjusted prices. The MSCI name-to-code mapping was checked by hand once. 10 names (delisted, merged, or the BJBR/BJTM ambiguity) were dropped.
