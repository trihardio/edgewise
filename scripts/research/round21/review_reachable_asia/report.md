# Review: reachable_asia (24 December 2026)

Rebuilt from the claim text, `feat.py` (the fact list) and the raw price files, with my own loader, ridge and book, before reading the lab's scoring, chain and book code.
All figures: local currency, dividends in, 1x, after costs, mean of ten start days. Tool runs: `run_yh.py`, `diag.py`, `spread.py`, `fix.py`; logs in `data/`.

| | Lab | My rebuild, lab's costs | Corrected | Verdict |
|---|---|---|---|---|
| my_quality 2007-26 | 14.7%, Sharpe 1.41, fall 32% | 13.5%, 1.44, 32% | **11.9%, 1.29, 32%** | WEAKER |
| hk_quality 2012-26 | 9.4%, 0.69, 40% | 12.2%, 0.86, 35% | **9.8%, 0.71, 37%** | HOLDS |
| sg_quality 2003-26 | 9.4%, 1.24, 24% | 9.4%, 1.26, 25% | **7.9%, 1.03, 38%** | WEAKER |

## What was checked for all three
- Future data: none found. Labels that end inside the traded year are left out; fills are at the next close; two or five sessions of delay cost 0.2 to 1.1 points.
- The eight versions land close to the lab's one by one. The gaps come from which version each January picks, and the choice is noisy.
- Books with a random score, same days and costs: MY -2.0% (best of 25: 1.1%), HK 0.7% (6.4%), SG 3.0% (4.9%). They are not the source of the return.
- Not market exposure: monthly beta to the equal-weighted list 0.38, 0.61, 0.22; alpha 11.0, 8.6, 7.8 points a year (t 6.3, 3.6, 5.6), before the corrections.
- Dividends on held ex-days match the price drop: MY 1.94% against 1.74%, HK 3.22% against 3.10%, SG 2.02% against 2.45%.

## Malaysia
- The spread is too low. The modelled half spread on held names is 0.17 to 0.19%. A high-low-close estimate on the same names gives 0.35%. In Singapore that estimate reads lower than the quoted spread (0.27 to 0.37%
  against 0.45%). Corrected: half spread at least 0.45%, and the January change of version is charged (the lab's chain switches for free). Twice the corrected cost: 9.6%.
- The floor of RM300,000 was the best of three here too: 10.1% at RM100,000 and 8.5% at RM1m, at the lab's costs.
- Missing dead names stay unrepaired. In my Singapore rebuild, using only names alive today adds 0.9 points a year (10.3% against 9.4%), not 0.2 to 0.5.
- Without 2020: 10.4%. The last two years made 5% and 2%.
- A 305% day in 5878 (11 February 2016) looks like a bad bar. Setting every daily gain over 25% to zero costs 0.6 points.

## Hong Kong
- Corrected for a half spread of at least 0.45%, a 10% tax on every dividend (more than the real one, which is on China companies) and version changes. It lands on the lab's number. Twice that cost: 5.0%. Without 2017: 7.6%.
- **The return sits in thin stocks:** with a floor of HK$5m a day it makes 5.1%, with HK$20m 4.4%, about the Tracker Fund's 4.4% (the lab's figure).
- Falls of 35 to 40% in every ungated version. 101 buyback companies have no price; the effect is not measured.

## Singapore
- The headline repeats to the decimal, but the 24% fall rests on one thing: 2001 being in the learning years. Learning from 2002 instead, the January choice drops the cash rule for 2005 to 2008,
  loses about half in 2008, and the chain makes 6.8% with a fall of 56%. Learning from any year 2002 to 2006 gives 2.8 to 6.0%, fall 51 to 56% (each trades from two years later).
  Before 2008 the two kinds of version were level (Sharpe 1.56 against 1.51), so nothing favoured the cash rule.
- Corrected series: half on the chain that learns from 2001, half on the one that learns from 2002, version changes charged.
- 2013 to 2024 made 2.9% a year, as the lab said. Every ended name to zero: 6.3%.

## Not checked
Whether a broker takes these orders (Bursa above all), minimum commissions, currency moves against the dollar or rupiah, real quotes in Malaysia and Hong Kong, the KLCI with dividends, the lab's sameness table and its `transfer.py`.

To rerun, in this order: `sglook2.py` (Singapore files to one table), `run_yh.py my drift`, `hk drift`, `sg drift`, then the other three. The big working files were deleted.
