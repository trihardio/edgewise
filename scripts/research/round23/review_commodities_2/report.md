# Review of commodities_2: Commodity Mix in small contracts (round 23, 25 December 2026)

## Verdict: WEAKER
The arithmetic is right, the expectation is too high, and the file handed in is the wrong book. It is not shown to add to the six books. The lab says that last part too.

| $40,000 book, over cash, 2005 on | A year | Sharpe | Fall | 2x costs | 2010 on | 2018 on | 2022 on |
|---|---|---|---|---|---|---|---|
| Lab's claim | 5.5% | 0.68 | 21.5% | 0.62 | 0.55 | 0.53 | 0.43 |
| My simulator, lab's weights and costs | 5.53% | 0.68 | 21.5% | | | | |
| My simulator, round 22 reviewer's weights, lab's costs | 4.73% | 0.60 | 28.7% | | | | |
| **Corrected: nine goods that trade, two-tick spreads, front rolls** | **4.5%** | **0.53** | **27.9%** | 0.41 | 0.37 | 0.36 | 0.32 |
| Corrected, round 22 reviewer's weights | 4.2% | 0.50 | 38.8% | 0.36 | 0.36 | 0.47 | 0.49 |
| Corrected, average of 28 book sizes and bands | 4.2% | 0.50 | 31% | | 0.36 | 0.38 | 0.43 |

Corrected by year, %: 05 0, 06 14, 07 18, 08 0, 09 22, 10 24, 11 -4, 12 -2, 13 7, 14 7, 15 -2, 16 5, 17 -7, 18 -17, 19 0, 20 31, 21 3, 22 -3, 23 6, 24 10, 25 3, 26 -2. Without 2020: 0.42.
Daily returns: `returns_mix_small_contracts_corrected.csv`.

## Faults
1. **Wrong returns file.** `returns_mix_small_contracts.csv`, as it stood at 08:25, is the $100,000 book from 1996 (6.5%, 0.73, fall 29.8%), equal to `data/small_100k.parquet` to the last digit. `last.py` writes the
   $40,000 book, then imports `robust.py`, which imports `micro2.py`, which overwrites the file. The claimed figures do belong to the $40,000 book (`data/small_40k.parquet`), and the portfolio test used that one.
2. **Two contracts hardly trade.** Yahoo's last bar for small heating oil (17 December) had volume 0 and for small gasoline (4 December) volume 1. On 24 December, a holiday session: MCL 45,677, MNG 6,143, MHG 4,164, but MZS 227, MZW 147, MZC 145, MZL 114, MZM 90, 1OZ 24. Yahoo keeps only one bar for them, so real
   spreads stay unmeasured. The lab assumes spreads of one tick in the grains; I charge two.
3. **It is not a book of 11 goods.** At $40,000 heating oil was never held, gasoline on 3% of days, crude 4%, copper 5%. It is five grains and oilseeds, gold and gas. Without its best three (corn, soybean oil, gold): 0.33 before costs. On the other weights, without corn, soybeans and gas: 0.10.
4. **Rolls.** The old prices are the December or November crop contract, one roll a year. The small contracts trade mostly near the front, so I charge front rolls. That costs about 0.03 of Sharpe.
5. **The drop rule sits inside normal behaviour.** "Out at a fall of 20%" would have fired in the lab's own run (21.5%). A 252-day stretch lost money 30% of the time.
6. **Sameness** with round 22's mix: 0.68 a day and 0.71 a week for the $40,000 book; the claimed 0.77 and 0.78 are not what I get for either size ($100,000: 0.74 and 0.76). Same bet either way.

## Does it add?
Round 22's portfolio simulator, crypto 1x / 2x.

| | Planned, own money | Planned, on top at 0.4 | Tested 2022-26 on top |
|---|---|---|---|
| Claimed book (my rerun, equal to the lab) | -0.8 / -0.5 | +0.6 / +0.9 | -1.1 / -0.3, t -0.8 / -0.3 |
| Corrected | -0.9 / -0.8 | +0.3 / +0.6 | -1.7 / -0.9, t -1.1 / -0.6 |
| Corrected, reviewer's weights | -0.8 / -0.7 | +0.5 / +0.9 | -1.3 / -0.4, t -0.9 / -0.3 |

## What held
- My simulator, written before I opened the lab's simulator code, gives the same years and the same trade count (231).
- 1995-2004, which the lab left out, is not worse on average: 0.59 over 28 runs (0.48 for the single run).
- Prices since April 2024 are fund returns. On repaired front prices the 28-run Sharpe since then is 0.25 instead of 0.40. With 2.7 years the error is about 0.6, and my roll repair is rough, so this decides nothing.

## Not checked
- I did not rebuild the family signals from raw data. I used two existing sets: the lab's, and the one round 22's reviewer wrote separately. I had read the lab's report first.
- Real spreads and depth of the small contracts, their volume on a normal day, and commissions.
- The two luck tests (7.5% and 1.0%) are read from the lab's log, not rerun.

Contract sizes: [small heating oil](https://cmegroup.com/markets/energy/refined-products/micro-ny-harbor-ulsd-gas_contract_specifications.html), [small farm contracts](https://www.cmegroup.com/articles/faqs/faq-micro-agriculture-futures.html).
Code: `my.py`, `grid.py`, `real.py`, `final.py`, `fetch2.py`, each with its log except the fetch.
