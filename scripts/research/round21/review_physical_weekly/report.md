# Review of physical_weekly (round 21, 2026-12-24)

Both claims hold. Returns are above Treasury bills, after costs, at 1x.

| | A year | Sharpe | Worst fall | Sharpe at 2x costs | Without best year |
|---|---|---|---|---|---|
| Grain Flow, claimed | 5.5% | 0.62 | 19.4% | 0.53 | 0.53 |
| Grain Flow, my rebuild (24 versions, not 73) | 5.2% | 0.59 | 20.9% | 0.50 | 0.48 |
| Farm Suppliers, claimed | 4.0% | 0.52 | 23.1% | 0.39 | 0.45 |
| Farm Suppliers, my rebuild | 4.9% | 0.62 | 24.3% | 0.50 | 0.51 |
| Farm Suppliers, the lab's procedure with its fault repaired | 4.6% | 0.58 | 22.4% | 0.47 | 0.51 |

I downloaded the USDA tables and Yahoo prices again. The futures prices are the same round 20 file the lab used.

## Grain Flow: HOLDS
- **Gap explained, and part of it was my fault.** My frozen rebuild gave 4.0%, Sharpe 0.47. It sold a market on every day with a missing return and bought it back (1,312 false exits, turnover 20x a year instead of 8x).
  I found this after seeing the gap. Held through those days it gives 5.2% and 0.59, correlation with the lab's file 0.92. My signals in the lab's own machine give 0.60. The lab's positions in my simulator give its file exactly.
- **Timing.** No future data found in the lab's code. One more week of delay on both feeds: Sharpe 0.56 against 0.62 on the same 50 versions, but 0.07 instead of 0.35 since 2023. Fill one day later: 0.65.
- **Prices.** In 2010-17 the file's soymeal, soyoil and Kansas wheat (Chicago wheat in part, 2014-17) run about a day behind Yahoo. The lab's positions on Yahoo front months, 2001 on: 0.60 against 0.67 on the file.
- **Years not used by the lab, 1987-89, inspections only:** net Sharpe 0.3 to 1.4 for the four spans. 1990-93: 0.02 to 0.26, about nothing; the lab's own test there gave -0.47.
- **Weak points.** Without 2010 and 2020: 0.44 (lab), 0.43 (mine). Since 15 July 2025: -5.6% (lab), +0.8% (mine), so the newest stretch depends on which versions are in the pool. Half-year block resampling: Sharpe 0.26 to 0.99.
- The idea and most of its years come from round 20, so this is not a fresh proof. Whole contracts are far too big for a $100,000 account at 1x; paper needs fractions.

## Farm Suppliers: HOLDS
- **Fault in the lab's data, and it hurt the lab.** Its share calendar lacks 214 sessions, mostly after US holidays when only the futures file has a row, and the return of those days is lost. Repaired: 4.6%, Sharpe 0.58.
  Bills on the net money and real hedge trades are charged in that number. Daily returns: `returns_farm_suppliers_corrected.csv`.
- **Held name by name,** with drift, daily return to equal weights, 0.15-0.40% a side and 3% borrow on ten smaller names: 4.7%, 0.61, and 0.47 at 2x costs (my rebuild).
- **Name choice.** Only the names of the lab's first look: 0.54. Only the names added later: 0.42, and 0.21 at 2x costs. So the edge is there in both, thinner in the small names.
- **Not market exposure.** Beta to SPY -0.01, mean net basket position zero. Always holding the hedged baskets: 0.22.
- **Luck.** Shifted signals through the whole repaired procedure, 60 times: 95% 0.29, best 0.43, against 0.58.
- **Weak points.** Without its two best years 0.41. To 2009 0.47, and before 2005 the first fertilizer basket is one share, Mosaic (then IMC Global). Fertilizer and machines were picked after a look at seven baskets on the same years;
  the lab's own honest figure over all nine baskets is 0.48, and 0.32 at 2x costs. The chemicals basket earns nothing (about 0).
- **Dead names.** Monsanto (2010-18) and Terra (to March 2010) added: no change (0.72 against 0.71, from mid-2010).

## NOT_CHECKED
- Potash Corp, Agrium and Syngenta, and every dead name before 2010: no prices on disk.
- First prints of the inspections: I read the lab's log (47 archived reports) and tested a longer delay, I did not download the archive again. Revisions of the export sales table.
- The lab's nine-basket figure, its three-fund version, its leverage table and its sameness table.
- Borrow really available for the small names on past dates.

## Files
`core.py` (rebuild, signals and simulators), `grain.py`, `gap2.py` (the repair of my own fault), `final.py` (gap and delay), `farm.py`, `labfix.py` (repaired lab procedure), `names.py`, `dead.py`, `early.py`, `attack.py`, `gap.py`; each has a `.log`. `./run.sh <name>` runs one.
