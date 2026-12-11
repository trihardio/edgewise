<!-- Saved by the lead from W2's hand-back, 2026-12-11 (the subagent could not write this file). -->

## W2 hourly, round 13: hand-back

**Nothing passed.** None of the 5 new hourly families reached the holdout. Both changes to existing strategies that reached it failed. There is no YAML to wire.

One clear new finding: on IDX hourly bars, buying with a limit order below the signal fills the losing trades. Round 7 found the same on daily bars. So "better entries at lower prices" costs money here.

I could not save `report.md`: the harness refuses report files from subagents. This message is the report.

### 1. What earlier notes already tested (hourly IDX)
| Idea | Where | Verdict |
|---|---|---|
| 8 hourly triggers (ORB, PDH break, VWAP reclaim, RSI-2, PDL sweep, squeeze, gap-down reversal, 20-day high), 1/5/15-session event study | 2026-11-26 Why known setups fail (D-072) | After 1 session none clears +0.4% net; 7 of 8 at or below 0 out of sample |
| The same 8 as v3, with breadth and strong-stock filters | round 3 (D-079) | Positive in sample, fail on Apr–Nov 2026 |
| Break-even at 1R, higher confluence floor, managed exits | round 5 (D-093) | 7 of 7 worse out of sample |
| Limit entries below the signal (daily bars) | round 7 (D-161) | Fill the losers |
| Intraday limit plans (crypto) | D-157, D-175 | Lose every year |
| Daily reversal, market washout, leaders in a weak market | Quant anomalies; Four new IDX ideas | Fail |
| N1–N5 below | none | New here |

### 2. What I ran
- **Prereg:** `scripts/research/idx_round13/w2_hourly/PREREG.md`, written before any signal or return was computed. Deviations are logged at its end.
- **Windows:**
  - A: the app's hourly cache, 2024-12-03..2026-11-27, design.
  - B: Kaggle bars, 2020-04-16..2021-10-31, design.
  - H: Kaggle bars, 2021-11-01..2023-01-06, holdout, one look.
- **Universe (U60):** the live scan's rule rebuilt each day from the previous close: 20-session median value traded ≥ Rp 1 bn, top 60.
- **Session-relative rules:** every rule names its bar by its place in the session (first bar, end of session 1, first bar of session 2, last continuous bar, closing auction). `worked_days.txt` shows each family firing under both clocks, including a Friday when session 2 starts at 14:00.
- **Simulator (`sim.py`):**
  - Fees 0.15% buy and 0.25% sell, plus one tick on every market or stop fill.
  - Limits fill only when price trades through them by a tick; ARA/ARB locks follow the band rules in force on each date.
  - It reproduces `engine.run` exactly: RSI-2 v3 and Sweep v3 on 20 stocks give 90 of 90 identical trades, largest R difference 5e-15.
- **ARB band 2020–23 (verified):** 7% from March 2020 to June 2023 ([Bisnis 2022-06-17](https://market.bisnis.com/read/20220617/7/1544935/ini-alasan-bei-pakai-strategi-arb-asimetris-7-persen-selama-pandemi), [Bisnis 2023-08-14](https://market.bisnis.com/read/20230814/7/1684509/auto-rejection-simetris-mulai-september-2023-ara-arb-saham-bisa-35-persen)). Symmetric from 2023-09-04 ([Bareksa 2023-08-31](https://www.bareksa.com/berita/saham/2023-08-31/bei-aturan-baru-batasan-persentase-auto-rejection-simetris-berlaku-mulai-4-september-2023)).
- **Bar sanity (`sanity.json`):**
  - Kaggle: 804 files, hours 9/10/11/13/14/15; the closing-auction bar is flat on 83–100% of days.
  - Live cache: 838 files, 7 bars a day, no 13:00 bar on Fridays.
  - 26 stocks per source have split-like jumps; trades spanning one are dropped.
- **Versions run on design data:** 19 new + 16 changes + 8 parents. Controls: 50 replicates on design data, 200 on the holdout.

### 3. Numbers

**New families**, best version of each, on design data. "Mean R" is per signal, with unfilled orders counted as 0. "Demo" is the Rp 100 m demo account under risk.yaml. The last column is the mean of the two controls (same stock / same time).

| Version | Win. | Signals | Fill | Mean R | Win % (break-even) | Net % | PF | Demo | Controls |
|---|---|---|---|---|---|---|---|---|---|
| N1d opening-flush limit | A | 681 | 21% | +0.002 | 36.4 (36.3) | −0.13 | 1.01 | −4.0% | +0.001/+0.015 |
| | B | 290 | 17% | −0.140 | 22.4 (42.0) | −1.98 | 0.40 | −12.0% | −0.003/−0.076 |
| N2b lunch-break washout, limit | A | 146 | 27% | −0.286 | 22.5 (45.9) | −0.80 | 0.34 | −4.6% | −0.130/−0.186 |
| | B | 34 | 9% | −0.355 | 0 of 3 | −1.28 | 0 | −0.8% | −0.187/−0.034 |
| N3d heavyweight overreaction | A | 233 | 27% | −0.242 | 31.7 (57.4) | −1.78 | 0.35 | −12.1% | −0.015/−0.207 |
| | B | 89 | 17% | −0.014 | 20.0 (21.3) | −1.64 | 0.93 | −2.6% | −0.023/−0.015 |
| N4b day after a ≥6.5% fall, limit 5% lower | A | 1,277 | 39% | −0.049 | 39.2 (44.0) | −1.13 | 0.82 | −18.9% | −0.054/−0.035 |
| | B | 424 | 62% | +0.120 | 49.0 (40.5) | +0.51 | 1.41 | −6.6% | −0.029/+0.107 |
| N5a closing strength, sell next open | A | 491 | 95% | −0.131 | 38.7 (48.2) | −0.46 | 0.68 | −36.8% | −0.353/−0.270 |
| | B | 341 | 97% | +0.066 | 51.5 (45.4) | +0.21 | 1.28 | +10.9% | −0.285/−0.246 |

- **All 19 versions lose in window A.** None met the design rule.
- **N2 at market loses 0.57–1.43R a trade**, and its controls lose almost as much.
- **N4 bought at the next open (N4c):** demo −76% (A) and −68% (B). Losers keep losing.
- **Order size:** 10–22% of N4 fills were larger than 5% of the signal bar's value traded; other families 0–12%.
- **N5 carries real but small information.** It beats both controls by 0.14–0.35R in both windows. After costs it lost in 2025–26 and paid only in the 2020–21 retail boom. Its reward:risk is 1:1 and only 5–26% of trades reach +3% net. It is not a strategy.
- **Rassam's targets:** no version reaches a win rate above 60% with R:R ≥ 2 and +3% net a trade.

**Changes to the 8 existing strategies** (design data):
- **L, a limit 0.5 ATR below the signal, live for one session: 0 of 8 qualify.** On the parents' own signals, in all 16 strategy-window cells, filled limits came from worse trades than unfilled ones:
  - Trades where the limit filled averaged −0.64 to +0.11R.
  - Trades where it did not fill averaged −0.04 to +1.39R.
  - Example: VWAP reclaim, window A: −0.29R on 257 filled against +0.82R on 151 unfilled (`design/adverse_selection.json`).
- **T, soft time stop removed and a 3R target added: 2 of 8 qualify.** Demo accounts, parent → change:
  - RSI-2: −0.5% → +8.0% in A; −31.8% → −23.3% in B.
  - Gap-Down: +6.5% → +13.4% in A; −17.3% → −14.1% in B.
  - Note: in window B, every parent except Squeeze and ABCD loses money.

**Holdout (H, one look):**

| Cell | Signals | Win % (break-even) | Mean R | PF | Bootstrap p5 | 2x costs | Demo |
|---|---|---|---|---|---|---|---|
| RSI-2 parent | 97 | 24.7 (51.7) | −0.505 | 0.31 | −0.69 | −0.74 | −12.3% |
| RSI-2 T | 94 | 14.9 (32.1) | −0.539 | 0.37 | −0.80 | −0.76 | −6.3% |
| Gap-Down parent | 33 | 36.4 (56.6) | −0.436 | 0.44 | −0.78 | −0.60 | −11.75% |
| Gap-Down T | 31 | 19.4 (32.5) | −0.444 | 0.50 | −0.85 | −0.58 | −11.9% |

- **RSI-2 T counts as an improvement** under the change rule: demo −6.3% against −12.3%, at 79.5 against 82 trades a year. **But it FAILS all 7 pass rules:**
  - mean R and PF: −0.54R, PF 0.37;
  - trade count: 94, under 100;
  - by half-year: all negative (−4.2R, −11.7R, −34.9R);
  - without its best 5% of stocks: −0.70R;
  - controls: below both (their 95th percentiles are −0.07 and −0.25).
- **Gap-Down T does not count** (−11.9% against −11.75%) and FAILS.
- No holdout trade exceeded 5% of its bar's value.

### 4. Rules that passed
None, so there is no YAML.

### 5. Not tested, and why
- **Closing-auction markdown reversal:** it needs a post-closing fill at the closing price, and there is no data on whether those fill.
- **15-minute bars:** the Kaggle minute set covers only the holdout window, so there is nothing to design on.
- **WIDE universe row:** the prereg runs it only for new-family finalists, and there were none.
- **Ex-dividend gaps:** not filtered.
- **Yahoo's ~10-minute IDX delay:** not modelled; next-open entries assume an instant reaction.
- **IHSG intraday:** there is no free hourly index series. The market measure is the median U60 stock.

### 6. Deviations (also in PREREG.md)
1. U60 needs 15 known sessions, so about the first three weeks of A and B have no universe.
2. `app_daily_value` first tried Yahoo for 43 Kaggle codes that are no longer listed. Every call failed and nothing was written to `data/cache`. It now reads the cache only.
3. **Inflated R on gap-through limit fills.** When a limit fills by a gap down to just above its stop, the risk is tiny and R balloons (SMGR +42.5R in N4a, window B). The engine does the same. This changed no verdict.
4. `finalists.json` was written before the holdout look.

No bug found in the loader. Survivorship caveat: the Kaggle list dates from about January 2023, so stocks delisted in 2020–22 are missing.

### 7. Files
Scripts, in `./scripts/research/idx_round13/w2_hourly/`:
- `PREREG.md`
- `data.py`, `sanity.py`, `panel.py`, `sim.py`, `reconcile.py`, `families.py`, `stats.py`, `run.py`, `select_finalists.py`, `worked.py`, `adverse.py`

Results, in `./data/results/research/idx_round13/w2_hourly/`:
- `sanity.json`, `reconcile.json`, `worked_days.txt`, `finalists.json`
- `design/new.json`, `design/parents.json`, `design/adverse_selection.json`, `design/rows_*.csv`
- `holdout/holdout.json`, `holdout/rows_*.csv`, plus the logs
- `cache/*_panel.pkl`: 397 MB. `panel.py` rebuilds it in about 30 s, so it is safe to delete.

Not checked: whether the 15% ARB from 2025-04-08 applies (one source only; it only matters for lock modelling in window A). The live 10-minute data delay is not modelled, so live results would be somewhat worse than these.
