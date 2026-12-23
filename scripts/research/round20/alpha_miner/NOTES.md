# alpha_miner notes (picked up again 2026-12-23 11:00 after the connection dropped)
Code: `am.c` formula machine, `am.py` panel/grammar/book/stats, `build_crypto.py` and `build_idx.py` panels, `s1.py` scores random formulas (real + 10 shuffled copies),
`s2.py` yearly picking at formula level, `s3.py`/`s5.py` the picks as one netted account after costs, `s6.py` size of search, `bag.py`/`bagnull.py` one independent search of 3,000 and its shuffled twin, `c1.py` sameness.
Timing: net[t] = open t to open t+1 less funding; weights known at close t-1 trade at open t.
## Found so far
- Crypto, all terminals (tag 1_150, 12,000 formulas): rolling 2022-11/2026 Sharpe 1.4-1.9, about +20-24% a year at gross 1, drawdown 9-15%. Correlation 0.44 with flow machine, 0.5-0.6 with the ML average.
- Crypto without flow, funding and premium terminals, neutral to them (2new): Sharpe 0.7-1.3, about +8-14%, correlation 0.0 with flow machine.
- IDX (4idx, 5idx): before costs Sharpe 1.4-2.1 against the pool, after costs -0.7: dead at formula level; not yet tested as one netted account.
## To do
Bags from 11new and 12 (independent searches), their shuffled twins, December 2026, 2x cost, one day late, evolution against random, IDX netted.
- 8 independent bags "all": Sharpe 1.36-1.93 each; averaged, slow5: 1.79, +25.7% a year, drawdown 10%, 2x cost +16.8%, December 2026 -0.1% (pool -14%). 6 bags "new": 0.35-0.89 each; averaged 1.02, +12.1%, 2x cost +4.8%, 2022 and 2023 negative.
- 32 shuffled searches: mean Sharpe -0.4, best 0.00. The edge is not search luck.
- IDX as one netted long-only account (`idxbook.py`): always in +6 to +17% a year with 59% drawdown and -45 to -55% in 2026; with a daily breadth gate about 0. Dead.
- Trading band (`band.py`): 0.2% of equity, trade to the edge, no smoothing: all 1.95, +29.6%, dd 8.5; every one of 16 settings 1.4-2.1. new 1.18, +15%, dd 9.
- `final.py`: miner_all 2x cost +21%, a day late +24%, without 2024 +23%, random coins with the same trading -8%; weekly alpha over round 19's four coin books only 2.9% a year (t 0.6). miner_new: 2x cost +8.5%, alpha 8.8% (t 1.65), correlation 0.0 with Flow.
- Refit monthly/quarterly/yearly: no difference; only two years of history: worse (`refit.py`).
- Concentrated (`conc.py`): 5 a side +43 to +56% a year but Sharpe 1.0 and 40% drawdown: worse than the wide book at 3x. On the 50 most traded coins, 10 a side: Sharpe 1.5-1.7, so the edge is not only in thin coins.
- Evolution (`evo.py`): bred 1.63 against random 1.93, bred 1.29 against 1.56: breeding overfits, random search with averaging is better.
- IDX votes (`idxluck.py`): against the same trading at random the votes add 14 to 17 points a year; with a slow breadth gate +11 to +14% a year, drawdown 43-46%. Missing piece is getting out. Next: formulas that may hold cash (mode 5, kind idxabs).
- Evolution, five bags: bred mean Sharpe 1.47, random 1.59; three shuffled runs about 0. Causality (`check.py`): scrambling the future changes no weight. Prices match the app's own candles (266 coins).
- IDX formulas that may hold cash (`absbook.py`, seeds 21, 22): +5.4% a year plus interest, drawdown 15%; fewer names (`abstop.py`) 5-14% with 20-67% drawdown, little since 2022. IDX: DEAD against the 43% IDX Vote Book.
- Running: seeds 31 and 32 (kind new), eight more "new" bags, then final.py new again.
- Finished 2026-12-23. `nest.py` (band also chosen on earlier years) is the main number: all +31.6%, Sharpe 2.06; new +11.1%, Sharpe 0.84. `facts.py` has the rest. See report.md.
- Known flaw: in `conc.py` "20 a side of top 50" keeps every coin on both sides; those four rows are meaningless.
