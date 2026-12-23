# Review of lab alpha_miner (2026-12-23)

| Claim | Lab | Corrected | Verdict |
|---|---|---|---|
| Miner All | +31.6% a year, Sharpe 2.06, worst fall 8.6% | **+21.5%, Sharpe 1.39, fall 13.6%** | WEAKER |
| Miner New | +11.1% a year, Sharpe 0.84, worst fall 10.3% | **+2.6%, Sharpe 0.23, fall 22.8%** | BROKEN |

All figures are 2022 to November 2026 at 1x, after costs, chained year by year.

## The fault
Five of the facts (`doi`, `oiq`, `ls`, `tta`, `ttp`: open interest and long/short ratios) come from round 11's download
(`crypto_round11/positioning/fetch_binance.py`). It fetched a coin only for the months it was in the top 100, plus the month before it
entered. So "this coin has a value" can mean that it is about to enter the top 100. The formula search skips coins without a value, and so
it reads the future. Round 19's `ml_crypto/report.md` already warned about these files.

- Ranks 101 to 150: long the coins that have the file and short those that do not gives Sharpe 5.6 before costs, +147% a year, up every
  year (`c7_shape.log`). Inside the top 100 the same trade still gives Sharpe 2.2 (`d1_missing.log`), so hiding the values past rank 100
  is not a full repair.
- Gaps in the other facts (funding, premium, spot) give Sharpe -0.2 to -0.7, so they do not flatter the result.
- The lab's own test scrambled future values. It could not see this, because the leak is in which files exist.

Smaller faults: each January choice also saw up to four days of the new year (`s2.py`, `ceil`), and the account was scaled by its average
gross over 2022-2026, which nobody knew in 2022.

## Step by step (Sharpe, % a year)
| Version | Miner All | Miner New |
|---|---|---|
| Lab's code, rerun (files identical) | 2.06, 31.6 | 0.84, 11.1 |
| January choices stop before 1 January | 1.85, 27.1 | 0.99, 12.2 |
| and the five facts hidden past rank 100 | 1.78, 25.8 | 0.26, 2.7 |
| and the five facts removed | 1.55, 21.1 | 0.27, 3.1 |
| **and scaled by past gross only (corrected)** | **1.39, 21.5** | **0.23, 2.6** |

The size of the January step is probably mostly noise: a few days change which formulas are picked, and Miner New went up.

## Corrected books by year
- Miner All: 2022 +0.6, 2023 +5.0, 2024 +36.7, 2025 +39.5, 2026 +29.5. Without 2025 +17.3%. 2x cost +13.9%, 3x +7.9%. Filled at 01:00 UTC
  +22.5%. A day late +17.4%. Weekly t 3.0. At 2x leverage +44.5% with a 25.7% fall.
- Miner New: 2022 -16.4, 2023 -1.9, 2024 +14.7, 2025 +19.1, 2026 +1.4. Without 2025 -1.2%. 2x cost -1.2%. Weekly t 0.5.
- **Miner All adds nothing to round 19.** After its four coin books -4.0% a year is left (t -0.8). The lab said +4.8% (t 0.95).
- Beta to the coin pool is 0.02 for Miner All, so it is not market exposure.

## Blind rebuild
`b1_build.py` (facts from raw bars), `rv.py` and `rv.c` (own formula grammar) say they were written from the claim text before the lab's code
was opened. An earlier reviewer, stopped half way, wrote them; I read them and used their saved books. One bag of 3,000 formulas each, so
compare with the lab's single bags (Sharpe 1.4 to 1.9).
- All facts: Sharpe 1.82, 2.04, 1.82. Without the five facts: 1.21, 1.27; the two averaged 1.35, +18.1% a year. This agrees with the correction.
- New: 1.23, 1.04, 1.19. Without the five facts: 0.97, 0.47; averaged 0.84, but Sharpe 0.26 at 2x cost and -6% in 2026. This version left out
  the lab's step that neutralises flow, funding and premium, so it is not a clean copy. The lab's 14 bags average 0.2 without the five facts.

## Not checked
- Real slippage on small coins. Costs are the brief's 0.05% a side plus 2 or 10 bps.
- A full search on random values with the real gaps (`c7_run.sh`) was not run; the simple trade above already shows the leak.
- The five facts with complete files for every coin. That needs a new download, and could honestly bring back part of the lost return.

## Files
`returns_miner_all_corrected.csv`, `returns_miner_new_corrected.csv` (five facts removed); `returns_miner_all_corrected_top100.csv` (hidden
past rank 100 only, still slightly flattered: Sharpe 1.51, +24.5%).
