# Part D: IDX round trip against the move, by tick band (liquid stocks, median value >= Rp 5 bn a day)
Kaggle 1m 2021-11..2023-01: 172 stocks; daily panel 2023-2026: 133 stocks. Round trip = 0.40% fees + one tick each side at the stock's median price. Cells: median over stocks of RT / median bar range (RT / median |close-open|).

| tick band | stocks | RT % | 1m | 5m | 15m | 30m | 60m | 1d |
|---|---|---|---|---|---|---|---|---|
| <200 (tick 1) | 23 | 1.88 | inf (nan) | 2.82 (nan) | 2.36 (nan) | 2.20 (2.8) | 1.30 (2.9) | 0.45 (1.18) |
| 200-500 (tick 2) | 33 | 1.84 | inf (nan) | 3.55 (nan) | 2.74 (nan) | 2.45 (3.1) | 1.47 (3.4) | 0.42 (1.05) |
| 500-2k (tick 5) | 67 | 1.39 | inf (nan) | 3.29 (nan) | 2.82 (3.7) | 2.65 (3.5) | 1.54 (3.4) | 0.43 (1.03) |
| 2k-5k (tick 10) | 28 | 1.01 | inf (nan) | 3.70 (nan) | 3.05 (4.4) | 2.35 (4.2) | 1.40 (3.6) | 0.40 (0.89) |
| >=5k (tick 25) | 21 | 1.02 | 5.64 (nan) | 3.42 (8.5) | 3.15 (6.5) | 2.86 (5.2) | 1.58 (3.6) | 0.32 (0.75) |

| liquidity tier | stocks | RT % | median range 1m / 5m / 15m / 30m / 60m % | share with RT < 25% of 60m range |
|---|---|---|---|---|
| 5-12bn | 49 | 1.59 | 0.00 / 0.28 / 0.60 / 0.68 / 0.96 | 0% |
| 12-50bn | 76 | 1.43 | 0.00 / 0.42 / 0.52 / 0.57 / 0.94 | 0% |
| >=50bn | 47 | 1.11 | 0.25 / 0.31 / 0.39 / 0.48 / 0.76 | 0% |

Stocks where RT < 25% of the median 60m range: 0 of 172; of the 15m range: 0; of the daily range (2023-26): 9 of 133.
