# Freeze: portfolio of passed sleeves (2026-12-22T02:17Z, before any correlation or combined return was computed)

Seen so far: only single-sleeve results, which round 17 had already published (rebuilt here by `sleeves.py`).
This measures diversification of known results. Every window below was read before, so no number here is unseen evidence.

**Sleeves, one unit each.** flow = Crypto Flow Book, 1x gross. gapA = Gap A on 100% of its account. listing = Listing Decay Short v0,
0.25% risk a trade. v10, altv4, hitB = IDX rules, 1% risk a trade in a cash account. These six are the PRIMARY set (each passed something).
EXTENDED adds hitA (failed its own drawdown line) and v36 (unpassed, booked at expiry), for information. LIT NQ is out: its file on disk ends 2022-12.

**Calendar.** UTC days, 2021-01-01 to 2026-11-27. IDX sessions are booked on their own date (they close 09:00 UTC). Correlations use 5-day
sums as well as single days, because of that 15-hour offset. Split shown: 2021-23 and 2024-26.

**Weights** are set on the first UTC day of a month from data through the day before, and held as constant fractions of equity until the next month.
Volatility s = std of the last 365 days, at least 90, never under half of the sleeve's own std to date (an idle IDX sleeve is not a safe one).
- **R1 equal risk:** weight = (B / 6) / s. B = sum of the stand-alone volatilities, 20% a year unless a drawdown target sets it.
- **R2 equal risk with correlation shrinkage (the primary):** equal risk contribution on the covariance with correlations of 5-day sums over 365
  days, cut by half toward zero; same B (the weights are scaled so that the sum of weight x s is B).
- **R3 volatility target and brake:** R2 weights x min(2, 10% / the trailing 60-day volatility R2 would have had), then x a brake: 1.0 down to a
  5% fall from the 365-day high, falling in a straight line to 0.25 at a 12% fall. The brake is read daily at the prior close.

**Money limits, always on.** Capital used: flow 0.5 a unit (perp margin with a buffer), listing 0.1, IDX 1.0 (cash, no loans), gapA 1.0. The total stays
at or under 1. gapA is the cash sleeve: it takes the smaller of its risk weight and what the others leave. If the others pass 1, all shrink together.
Unit limits: flow 2, listing 4 (1% risk), gapA 1, each IDX sleeve 1. Rebalancing cost on each weight change: 0.15% of crypto notional, 0.175% for
gapA, 0.7% for IDX.

**Limits of config/risk.yaml, as a separate run.** Alts 15%, majors 30%, IDX 60%, open risk 5%, halt at a 15% fall (flat 30 days, then a new peak).
Counted two ways: gross notional of every leg, and long legs only. Each limit is also run alone.

**Haircuts.** H0 none. H50: every sleeve's mean cut by 50%. H50+: v10 and altv4 cut by 75% (2018-26 are their tuning years), the rest 50%.
H50+ is the number to plan with.

**Bootstrap.** Whole calendar months drawn with replacement, 4,000 paths of the same length, 5th to 95th percentile. Three-month blocks beside it.

**Test.** The portfolio beats the best sleeve alone if, under H50+, R2 earns more a year than every single sleeve when each is sized to a 95th
percentile bootstrap drawdown of 15% inside the money limits, and does so in at least 90% of paired bootstrap paths. Otherwise: not shown.

**Today's setup for the before / after.** Three accounts of equal size, no transfers: listing at 1% risk (open risk capped at 5%), flow at 1x, IDX with v10 and altv4
at 0.3% risk each. Four weight versions in all (R1, R2, R3, today). Nothing is tuned after this line.
