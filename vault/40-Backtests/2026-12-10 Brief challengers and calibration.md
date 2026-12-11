---
type: backtest
strategy: "Brief direction calls: champion and challengers, calibration (round 12)"
symbols: [IDX:COMPOSITE, BINANCE:BTCUSDT.P, "alts basket (50 most traded USDT-M perps except Bitcoin)"]
timeframe: 1h, 1d
period: "IHSG 2010-2019 design, 2020-2026 spent (look 3); crypto hourly design to 2023-12; crypto next day design 2021-2023"
engine: walk-forward ridge logistic (predict.walk_forward), bagged ridge, regime interactions, exact McNemar with Holm
verdict: partial
tags: [backtest, brief, ihsg, crypto, direction, calibration, challengers, round-12]
source: claude
updated: 2026-12-10
---
# 2026-12-10 Brief challengers and calibration

Parts B and C of [[2026-12-10 Brief models round 12]]. Pre-registered in `scripts/research/brief_r12/PREREG.md`.
Code:
- `src/edgewise/brief/challengers.py`, `src/edgewise/brief/tournament.py`;
- research scripts `scripts/research/brief_r12/{ihsg,crypto,crypto_calib}.py`.

**Verdict: no challenger shows an edge. Several pass design by a hair and now run in shadow.** Live calls will decide,
under a rule fixed before any of them were logged. The direction calls stay a lean, as before ([[2026-11-26 IHSG
direction model]], [[2026-12-01 Crypto hourly forecast]]).

## The promotion rule (in code, `tournament.standings`)
A challenger replaces the champion for one call when all three hold on live calls scored since its first logged row:
1. **Enough calls:** at least N calls (IHSG 120 sessions; crypto hourly 720 hours per side; crypto next day 120 days).
2. **Significant against the champion:** an exact one-sided McNemar test, on the days the two disagree on the side,
   gives p < 0.05 after Holm across the family's challengers.
3. **Better than the base rate:** its hit rate beats the commoner side (always up or always down) on the same rows.

Until then the Brief shows it as "shadow" and never uses it for the call.

The log is `data/brief-shadow.csv`. The first row for a key is kept and never rewritten.

## IHSG next session (design 2010-2019, n = 2,389; admission: Brier not above the champion)
Sources: `scripts/research/brief_r12/ihsg_design_out.txt`, `ihsg_spent_out.txt`.

| Call | Challenger | Brier, champion → challenger | Hit, design | Admitted | 2020-2026 hit (look 3, spent) |
|---|---|---|---|---|---|
| 16:30 | `rupiah_ecb` (ECB USD/IDR instead of Yahoo IDR=X) | 0.24726 → 0.24715 | 55.0 → 54.7 | yes | 52.9 → 52.9, p×3 = 1.0 |
| 16:30 | `nickel_coal` (NICK.L, ARLP as a coal proxy) | 0.24726 → 0.24702 | 55.0 → 54.9 | yes | 52.9 → 52.8, p×3 = 1.0 |
| 16:30 | `bagged` (25 bootstrap ridge fits on 70% of the columns) | 0.24726 → 0.24724 | 55.0 → 55.0 | yes | 52.9 → 52.3, p×3 = 1.0 |
| 16:30 | `regime` (columns × high-volatility flag) | 0.24726 → 0.24719 | 55.0 → 54.9 | yes | 52.9 → 52.0, p×3 = 1.0 |
| 08:45 | `rupiah_ecb` | 0.21790 → 0.21790 | 64.8 → 64.5 | yes | 61.3 → 61.4, p×3 = 1.0 |
| 08:45 | `nickel_coal` | 0.21790 → 0.21832 | 64.8 → 64.6 | no | — |
| 08:45 | `bagged` | 0.21790 → 0.22008 | 64.8 → 64.4 | no | — |
| 08:45 | `regime` | 0.21790 → 0.21848 | 64.8 → 64.1 | no | — |

**The 2020-2026 column is history on a spent period, never an edge.** On it, always up was right 52.2% of sessions.
The Brier gains that admitted the 16:30 challengers are 0.00002 to 0.00024, which is noise-sized. They are in shadow
because the rule admits them, not because they look better.

**Data check:** Yahoo `IDR=X` against the ECB rate on 5,526 common days.
- Median gap 0.26%.
- 141 days more than 2% apart.
- Source: `scripts/research/brief_r12/ihsg_sanity_out.txt`.

## Crypto (log-loss gain over the base rate, ×1e-4; admission: with DVOL at least without, and above 0)
Sources: `scripts/research/brief_r12/crypto_design_hourly_out.txt` and `crypto_design_daily_out.txt`.
DVOL comes from Deribit's public `get_volatility_index_data`.

| Call | Ridge | Without DVOL | With DVOL [95%] | Admitted |
|---|---|---|---|---|
| Bitcoin next hour | 0.1 | +62.91 | +62.23 [50.22, 74.31] | no |
| Alts next hour | 0.1 | +46.63 | +46.82 [36.69, 57.00] | yes (gain +0.19) |
| Bitcoin next day | 1.0 | +16.78 | +19.33 [−42.48, 80.80] | yes (interval spans 0) |
| Alts next day | 1.0 | +53.27 | +58.84 [1.45, 115.21] | yes |

## Calibration (Part C)
Sources: `scripts/research/brief_r12/ihsg_calib_out.txt` and `crypto_calib_out.txt`.

"Off" means a calibration error (ECE) above 2 points, or any bin with 100+ rows more than 5 points away.

| Call | Rows | ECE | Worst big bin | Off | What ships |
|---|---|---|---|---|---|
| IHSG 16:30 | 2,389 (2010-19) | 1.53 | 1.48 | no | unchanged |
| IHSG 08:45 | 2,389 (2010-19) | 4.69 | 8.41 | yes | temperature a = 1.195 |
| Crypto hourly, 8 calls | about 24,830 each (2024-26, spent) | 1.01-1.75 | up to 3.12 | no | unchanged |
| Bitcoin next day | 1,065 (2024-26, spent) | 2.05 | 2.28 | yes | shown chance shrunk, a = 0.2 |
| Alts next day | 1,065 (2024-26, spent) | 5.40 | 4.93 | yes | shown chance shrunk, a = 0.31 |

**The temperature is p' = sigmoid(a · logit p)**, with no intercept, so the side of 50% never changes.
- **08:45 call:** it was under-confident (for example, the 0.4-0.5 bin went up 37.1% of the time). a = 1.195 sharpens
  it. The tier record is recomputed on p'.
- **Crypto next day:** it was over-confident, so the shown chance moves towards 50%.
  - `p_up_model` keeps the raw chance.
  - The log keeps the raw chance.

## Live so far
- **Shadow rows:** the first ones were written by the live API on 2026-12-10, 06:21 GMT+8.
- **One flawed row:** the 16:30 `nickel_coal` row for the 9 Dec session is a copy of the champion. The price cache did
  not hold NICK.L and ARLP yet, and the old code then fell back to the champion's columns.
  - The fix: the challenger now sits out when its inputs are missing (`challengers.cols_for`, with a test).
  - Under the log's keep-first rule, the row stays. It counts as one tied call.
- **Crypto hourly champion:** 1-9 Dec, 138 outcomes per side (`data/crypto-forecasts.csv`, h = 1).
  - Bitcoin hit 44.2% [36.2, 52.5]. The test hit was 53.5%; one-sided binomial p = 0.018.
  - Alts hit 44.2% [36.2, 52.5]. The test hit was 53.0%; p = 0.024.
  - The commoner side was 54.3% and 55.8%.
