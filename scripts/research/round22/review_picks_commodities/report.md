# Review of picks_commodities (round 22, 24 December 2026)

The task said an earlier attempt had left work and a NOTES.md here. The folder did not exist, so all of this was done in one run from zero.

## Verdict
| Claim | Verdict | Lab: a year / Sharpe / worst fall | My rebuild | 2x costs | No best year | Correlation a day |
|---|---|---|---|---|---|---|
| Commodity Mix, no curve | **HOLDS** in futures | 5.2% / 0.73 / 19.8% | **5.35% / 0.74 / 22.0%** | 0.56 | 0.70 | 0.85 |
| its fuller version | holds | 6.4% / 0.86 / 14.2% | 6.5% / 0.86 / 15.8% | 0.67 | 0.82 | 0.92 |
| China Commodity Ranks | **HOLDS** as a moonshot | 4.6% / 0.80 / 9.9% | **5.05% / 0.89 / 9.9%** | 0.76 | 0.65 | 0.96 |

All figures are over cash, after costs, at most 1x. My signals, sizing and simulator were written from the claim's text; the lab's signal code was opened afterwards. I had seen its notes, report, loader and logs before that.

**What to expect from the mix on paper is less than the headline.** Since 2010 it makes 3.3% a year at 0.49. In the 17 real funds that a 100,000 dollar account can hold, 2012 on, the lab's own weights give 0.45 with free borrow,
**3.0% a year at 0.40 with a fall of 26% when borrow costs 1%**, and 0.30 at 3%. Buys only: 0.27 with a fall of 51% (my weights). Judge the paper account against about 3% and 0.4, not 5.2% and 0.73.

## Commodity Mix
- **By year, mine:** 95 8, 96 13, 97 -4, 98 14, 99 11, 00 16, 01 3, 02 -3, 03 5, 04 14, 05 6, 06 9, 07 15, 08 12, 09 4, 10 12, 11 -5, 12 -5, 13 8, 14 10, 15 1, 16 0, 17 -5, 18 -8, 19 -5, 20 14, 21 12, 22 -1, 23 4, 24 13, 25 11, 26 3.
- **Prices.** My panel from the raw contract files equals round 19's in all 26 markets (correlation 1.000). The change of source in April 2024 looked suspicious: the same rule had shown -0.14 on the old rebuilt prices and +0.80 on funds.
  It survives: other funds and another roll repair 0.74, no Yahoo fronts at all 0.75, fund fees given back 0.74. The lab's weights on my prices give 0.74.
- **Choice.** Best tenth 0.81, everything above zero 0.74. Skew, calm, reversal and season were offered and never chosen, as the lab says. Filled five days later 0.74.
- **Luck.** Whole procedure on wrong signals, 24 draws: dealt to the wrong commodity mean 0.17, best 0.40; 1 to 10 years late mean 0.00, best 0.30; real 0.69 from 2000.
- **What carries it.** Own trend alone 0.63. The two position families lose (-0.05 and -0.25), value was never chosen in my build. Buys 0.84, sells 0.18. Holding everything 0.41 with a fall of 48%.
- **Not said by the lab:** without the goods-in-store family THIS version drops to 0.59 (their weights) or 0.57 (mine), and to -0.01 or 0.22 in 2010-17. The lab gives 0.77, which is the fuller version. That family was found by rounds 20 and 21 on the same years.
  Without the best three markets (corn, soybeans, palladium) 0.57 (theirs) or 0.43 (mine).
- **Picks** (mine, no-curve version), five a side at month ends: after 60 days right 56%, average +1.19%, win 10.4, loss 10.4; after 5 days 51% and +0.05%. The lab's 55% and +1.24% for the fuller version are fair.

## China Commodity Ranks
- **By year, mine:** 19 -3, 20 14, 21 3, 22 6, 23 -6, 24 5, 25 6, 26 10. Yearly choice made on my own Western facts to 28 March 2024.
- **Prices are real:** weekly correlation with the same goods in the West, every year: gold 0.59 to 0.87, silver 0.75 to 0.97, copper 0.51 to 0.87, oil 0.50 to 0.86. No double or zero rows in the 62 products. Tick sizes were read from the prices themselves, year by year.
- **Luck.** Signals dealt to the wrong products: none of 100 as good (95% mark 0.34, best 0.72). Late signals, measured from 2022: 95% mark 0.68, best 0.82, real 0.86.
- **Weak points, as the lab says:** 7.4 years, two of them losing; 0.44 without the best five products (lab 0.40); sells 0.06; filled 20 days later 0.69. Holding everything 0.48, the same as the lab's.
  At 10% risk 9.5% a year with a fall of 24%.

- Green days, weeks, months: 54, 56, 59%, worst day -2.2%. The t-value of the whole sample is 2.4. A held contract could not trade on 0.13% of product-days at most.

## Both together
Correlation 0.13 a day. Both at 1x since July 2019 (2x gross in all): 12.8% a year, 1.23, fall 12.7%, 1.04 without the best year (lab 11.6%, 1.18, 13.0%). The mix alone: green 52, 57, 58%, worst day -2.6%, t-value 2.0 since 2010.


## Gaps between the two builds
Different windows and scales for the same facts, my position-report facts (9 against about 33), and my simulator lets positions drift between fills. The lab's weights in my simulator match their file at 0.997, so the simulators agree.
Only single years differ: 2002 (-3 against 4), 2003 (5 against 10), 2004 (14 against 7).

## Not checked
- Fresh downloads of the raw data: I used the lab's Sina, CFTC and Yahoo files and the round 19 to 21 files on disk. The robots.txt statements were not checked either.
- Real borrow fees fund by fund: 1% and 3% are assumptions. At least nine fund days with a jump over 40% (copper, coffee and hogs in London, 2012 to 2017) were blanked as price errors.
- How much the inspection and export-sales figures were revised after first release.
- Chinese products the lab did not download, and the correlation with other rounds' books.

## Files
`w_mix.py` (mix), `w_full.py` and `w_panel.py` (prices), `goods.py`, `w_attack.py`, `w_opts.py`, `w_lab.py`, `w_fuller.py`, `w_luck.py`; `cn_panel.py`, `cn_run.py`, `cn_choice.py`, `cn_real.py`; `sim.py` for both.
Rebuilt daily returns: `returns_west_mix_no_curve_rebuilt.csv`, `returns_west_mix_fuller_rebuilt.csv`, `returns_china_rebuilt.csv`, and `returns_mix_no_curve_17_funds.csv` (the lab's weights in funds, 1% borrow).
