# N1-40 in the book at 0.25% risk; hourly path noise (round 14.5 A)

Daily: return % (symbol order, maxDD) and the 50-order median [5th-95th]; share of orders beating the same book without N1.

| book | k | design | validation | beats without N1 (design / val) |
|---|---|---|---|---|
| BASE + N1-40 @0.25% | 1x | +238.4 (dd -20.5; without +220.9); med +235 [+177, +282] | +160.1 (dd -34.4; without +190.2); med +110 [+40, +182] | 0.74 / 0.42 |
| BASE + N1-40 @0.25% | 2x | +79.3 (dd -29.8; without +85.4); med +94 [+62, +131] | +88.3 (dd -39.8; without +102.3); med +52 [+2, +110] | 0.72 / 0.38 |
| G2 + N1-40 @0.25% | 1x | +256.4 (dd -14.6; without +262.5); med +241 [+177, +312] | +166.1 (dd -26.0; without +263.8); med +176 [+73, +280] | 0.10 / 0.40 |
| G2 + N1-40 @0.25% | 2x | +120.2 (dd -23.9; without +144.6); med +120 [+84, +160] | +111.6 (dd -32.0; without +230.7); med +140 [+39, +206] | 0.32 / 0.40 |
| W1-BEAR-OFF + N1-40 @0.25% | 1x | +245.4 (dd -14.7; without +250.7); med +243 [+177, +291] | +222.7 (dd -21.9; without +198.7); med +171 [+76, +271] | 0.40 / 0.54 |
| W1-BEAR-OFF + N1-40 @0.25% | 2x | +82.2 (dd -27.6; without +102.4); med +100 [+65, +138] | +146.8 (dd -27.1; without +141.0); med +109 [+46, +186] | 0.54 / 0.50 |

## Hourly books: 50 random same-day orders (paired by trade), return % median [5th-95th], share beating BASE

| window | version | 1x | 2x | beats BASE 1x / 2x |
|---|---|---|---|---|
| kaggle_2020_2023 | BASE | -29.5 [-35.8, -22.5] | -55.8 [-59.8, -50.5] | 0.00 / 0.00 |
| kaggle_2020_2023 | H-OFF | +11.1 [+7.0, +15.5] | +4.6 [-1.3, +11.0] | 1.00 / 1.00 |
| kaggle_2020_2023 | H-Q | +6.7 [+5.9, +7.4] | +2.2 [+1.1, +3.1] | 1.00 / 1.00 |
| app_2024_2026 | BASE | -2.6 [-19.2, +11.6] | -37.9 [-47.2, -26.1] | 0.00 / 0.00 |
| app_2024_2026 | H-OFF | +20.9 [+18.0, +25.6] | +10.5 [+6.3, +15.1] | 1.00 / 1.00 |
| app_2024_2026 | H-Q | +2.1 [+2.1, +2.1] | -2.9 [-3.4, -2.9] | 0.66 / 1.00 |