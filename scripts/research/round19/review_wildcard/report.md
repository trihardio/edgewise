# Review of lab "wildcard": Discount Snapback (2026-12-22)

## Verdict: HOLDS. Plan on about 23% a year before tax, not 27%.
I rebuilt the rule from its description before opening the lab's code: own features, own ridge and boosted trees, own slot book.

| 2006 to 21 Dec 2026, after costs | % a year | Sharpe | Worst fall | 2016 on | 2023 on |
|---|---|---|---|---|---|
| Lab's chain | 27.1 | 1.20 | 53% | | |
| My chain, repaired data, all 252 funds | 26.7 | 1.11 | 51% | 22.9 | 19.5 |
| My chain less 3 points a year for dead funds | 22.9 | 0.98 | 52% | | |
| All 60 versions averaged, no choice | 21.3 | 0.99 | 59% | 20.8 | 19.0 |
| No-learning formula (swap gap 2%) | 24.4 | 1.16 | 51% | 22.3 | 21.7 |
| Average fund | 7.3 | 0.54 | 51% | 7.6 | 9.2 |
| SPY | 10.8 | 0.63 | 55% | 14.2 | 19.3 |

By year: 06 +64, 07 +12, 08 +7, 09 +124, 10 +24, 11 +15, 12 +14, 13 +33, 14 +33, 15 +17, 16 +27, 17 +34, 18 -1, 19 +28, 20 +49, 21 +37,
22 +8, 23 +21, 24 +20, 25 +15, 26 +22. Daily correlation with the lab's chain: 0.90.

## Tried to break it
| Test | Result |
|---|---|
| Future data | None found. Labels end before 1 January, NAV of day t is used for a fill at the close of t+1, NAV moves line up with same-day prices |
| Costs x2 (re-chosen at that cost) | 15.7% (lab 15.5%) |
| Costs x3 | 13.8% because my chain re-picks slower versions; the lab kept its picks and got 4.9% |
| A harsher spread estimate (0.37% median against 0.21%) charged on the same trades | 14.2% |
| One more day late | 17.0% (lab 18.9%) |
| Fund labels shuffled, same rule and costs, 20 runs | median 2.5%, best 5.6% |
| Without 2009 | 23.1% |
| Without the 10 most profitable funds | 25.8% against 21.5% for the same version |
| Each half of the funds | 23.1% and 20.0% |
| Daily moves capped at 5% | 22.5% against 21.5%, so bad prints do not make the profit |
| Entries on zero-volume days | none; median entry trades $1.5m a day, lowest tenth $0.65m |
| Gain over SPY, bonds and the average fund, % a year | 2006 on +14.9 (t 5.6); 2016 on +10.8 (t 3.3); 2023 on +6.2 (t 1.5) |

## What I would correct
1. **The spread estimate is the main uncertainty.** My first repaired run made 15.7% only because I averaged two-day spreads after zeroing the
   negatives, which reads high on liquid funds. The lab averages first. Theirs is a fair estimator, but real spreads decide between 14% and 27%.
   Record the real bid and ask at every paper fill.
2. **The dead-fund test starts in 2011** (the fails-to-deliver file starts in January 2010), so it says nothing about 2007 to 2009, when some
   closed-end funds collapsed. The 2008 figure (+33% lab, +7% mine) is the least trustworthy year. If four of ten slots had each lost 60% in
   that stretch, the chain falls from 26.7% to 25.2%.
3. **Yahoo is wrong for DHY and IGR.** Their dividends are split-adjusted for all years but their prices only back to 2 January 2026, so `adj` shows
   +185% and +27% a year for 2006 to 2025. The truth is about 7% and 3%. My first run made a false 46% from this. The lab's panel drops both, by a
   side effect of its split repair. Any live version must exclude or repair them on purpose.
4. **Five living funds are missing from the lab's panel** (CRT, DHY, FMY, IGR, MIN), and NAVs before later reverse splits need rescaling. I put them
   back; the result barely moves.
5. **The yearly pick is not stable.** The lab lands on `mix`, 10 funds, lambda 2; mine lands on `lin5`, 10 funds, lambda 1.5. Judge it by the average
   of all versions (21% to 24%).
6. **Recent years:** the lab's chain shows no gain since 2023; mine shows +6.2% a year with t 1.5. That is not proof either way. It kept pace with SPY.

## Not checked
Whether each NAV was public on the evening of its date in the early 2000s, real quotes, the lab's opening-fill and hourly-bar claims, its thin-fund
and tax runs, and its price-only dead-fund figures (I read that code, did not rebuild it).

Files: `load.py` (loader and split repair), `rebuild.py` (forecasts), `sim.py` (book), `final.py` (chain and stress), `decomp.py` (gap to the lab),
`checks.py`, `stress.py`. Returns: `returns_discount_snapback_corrected.csv` (no dead-fund haircut taken off).
Runs: `rebuild.py`, then `final.py`, then the rest. LightGBM comes from `ml_crypto/data/pylib`.
