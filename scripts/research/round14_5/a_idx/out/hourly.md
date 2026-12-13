# Hourly IDX book (round 14.5 A, task 4)

Rp 100 m, 1% risk x multiplier, config/risk.yaml limits, one position a stock; one account per window. H-OFF = W1's OFF cells off, REDUCED cells full size; H-Q = REDUCED cells at 0.25x. W1's calls were made from these same cells (in-sample). D-187: Rassam chose to keep the 8 hourly rules scanning.

| window | version | ret 1x / 2x | maxDD 1x | taken | mean R taken | sum R all | P&L bull / mixed / bear (1x) |
|---|---|---|---|---|---|---|---|
| kaggle_2020_2023 | BASE | -39.0 / -61.0 | -42.6 | 406 | -0.230 | -327.8 | -28.0 / +2.8 / -13.8 |
| kaggle_2020_2023 | H-OFF | +11.9 / +9.6 | -3.8 | 45 | +0.623 | +76.8 | +0.0 / +5.2 / +6.8 |
| kaggle_2020_2023 | H-Q | +5.6 / +1.2 | -2.5 | 75 | +0.336 | +19.2 | +0.0 / +4.7 / +1.0 |
| app_2024_2026 | BASE | -2.0 / -36.0 | -12.4 | 362 | +0.013 | +73.4 | -4.8 / -0.3 / +3.2 |
| app_2024_2026 | H-OFF | +19.0 / +7.0 | -4.7 | 65 | +0.229 | +28.3 | +0.0 / -1.2 / +20.2 |
| app_2024_2026 | H-Q | +2.1 / -3.0 | -3.3 | 95 | +0.184 | +7.1 | +0.0 / -4.2 / +6.3 |

Literal 'REDUCED read as off' (PREREG deviation 1): all 8 rules off in every regime = cash, 0%.

## P&L by rule inside each account (1x, %)

| window | version | abcd-reversal | gap-down-reversal | opening-range-break | prior-day-high-break | rsi2-snapback | squeeze-release | sweep-reclaim | vwap-reclaim |
|---|---|---|---|---|---|---|---|---|---|
| kaggle_2020_2023 | BASE | -1.1 | -12.2 | +0.6 | +0.4 | -15.8 | +4.0 | -10.7 | -4.2 |
| kaggle_2020_2023 | H-OFF | +0.0 | +0.0 | +7.0 | +0.8 | +0.0 | +0.5 | +2.3 | +1.4 |
| kaggle_2020_2023 | H-Q | +0.0 | +0.0 | +0.6 | +0.2 | +0.0 | +1.7 | +0.8 | +2.3 |
| app_2024_2026 | BASE | +1.5 | -5.3 | +7.7 | -3.5 | -7.5 | -1.2 | +2.1 | +4.2 |
| app_2024_2026 | H-OFF | +0.0 | +0.0 | +22.4 | +0.3 | +0.0 | -3.3 | +4.3 | -4.7 |
| app_2024_2026 | H-Q | +0.0 | +0.0 | +6.3 | -0.8 | +0.0 | -0.8 | +0.3 | -2.9 |