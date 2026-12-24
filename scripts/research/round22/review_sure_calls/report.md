# Review: After a Scare, capped (lab sure_calls): HOLDS, as the thin MOONSHOT the lab calls it

**Verdict: HOLDS, with four facts in the claim to correct.** My own rebuild, written from the rule text and fresh Yahoo, Cboe and VIX futures files before the lab's code was opened, earns
**3.4% a year, Sharpe over bills 0.85, worst fall 4.8%** for 2009 to 21 December 2026 (lab: 3.5%, 0.90, 4.8%). Treasury bills alone paid 1.44%, so the short itself adds **1.9 points a year**,
and 1.4 since 2012. It is a quiet add-on, not an income.

| Year | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Lab | 5.8 | 6.0 | 3.9 | 5.9 | 0.1 | 0.0 | 0.1 | 0.3 | 0.9 | 1.9 | 2.1 | 7.8 | 3.5 | 4.9 | 7.0 | 5.1 | 4.1 | 3.8 |
| Mine | 4.7 | 6.0 | 3.9 | 5.9 | 0.0 | 0.0 | 0.0 | 0.3 | 0.9 | 1.9 | 2.1 | 7.5 | 3.5 | 4.8 | 7.0 | 5.1 | 4.1 | 3.8 |
| Mine, above bills | 4.6 | 5.9 | 3.8 | 5.8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7.1 | 3.5 | 2.7 | 1.8 | 0 | 0 | 0.1 |

Daily returns of the rebuild: `returns_after_a_scare_rebuild.csv`. Running the lab's functions on its own data gives its file back exactly.

## Correct these in the claim
1. **10 scares, not 20.** The lab counted scares with VIX over 20. The chain picked VIX over 25 with a normal curve in every single year, and that signal had 10 scares (same rule: 42 quiet sessions
   between). Four stretches, spring 2009, summer 2010, autumn 2011 and 2020, made 28.9 of the 34.4 points earned above bills; with 2021-22 it is 32.8.
2. **No position in more than half of the time.** A short was open on 45% of days and on none from 2013 to 2019 or in 2025. "Years 100% green" is Treasury bills in those years.
   The short added more than 0.1 point in 9 of 18 years.
3. **The 2009 pick is noise.** At the end of 2008 the winning signal had 4 signal days, and all five caps tie. The lab credits each day's bills one day late, which gives versions with tiny positions
   a false training Sharpe (1.17 instead of 0.84) and picks the 252-session hold; with bills on the right day it is the 63-session hold. Without 2009 the chain earns 3.3%, Sharpe 0.80.
4. **The cap leaks by one slice.** The lab checks the cap before it adds the day's new slice, so the short can end the day up to 0.8% of the account above it. I check after. This is the whole gap in 2020
   (7.8 against 7.5) and most of the one in 2009; the pick in point 3 is the rest.

## Attacks it survived
- **Future data:** none found. Signal at the close, fill at the next close. One more day of delay: 3.5%, 0.91. Cap filled at the next close instead of the same one: 3.5%, 0.87.
- **Prices:** my UVXY returns equal the lab's to the last digit, and follow VIXY at 1.99 times to February 2018 and 1.48 times after. The two large gaps against VIXY are 6 February 2018 and 5 August 2024. My
  VIX futures index matches the lab's (correlation 0.9999).
- **Before UVXY existed (listed 4 October 2011):** 10.4 of the 34.4 points come from there. A plain 1x VIX note, which could be shorted from 2009, gives the same chain: 3.4%, 0.89. A 2x fund: 3.3%, 1.02.
- **Costs:** twice the costs and borrow 3.3% (lab 3.4%). Borrow at 25% a year 3.2%, Sharpe 0.77. Borrow at 30% for 63 sessions after VIX over 25: 3.2%, 0.75. Real past borrow fees: NOT CHECKED, no free history.
- **Without 2020, its best year:** 3.2% a year, Sharpe 1.07.
- **Neighbours of the 2027 pick** (VIX 20 to 30, curve 0.90 to 1.00): all 35 positive, Sharpe 0.47 to 1.06 from 2009, 0.49 to 0.99 from 2012.
- **Sameness:** different, closest 0.41 daily, as claimed.

## Where it is weak
- **Luck:** the signals shifted to 200 random dates, with the whole yearly choice rerun. None reaches its Sharpe from 2009. From 2012, 14% do (random median 0.42, real 0.64).
- **Since 2012 a plain UVXY short does as well.** Held all the time at 1.9% of the account it has the same swings and adds 1.5 points a year against 1.4 here, with a 5.0% fall. The lab does not say this.
- **Beyond the S&P:** 1.2 points a year from 2009 (t 2.8), 0.8 from 2012 (t 1.9).
- **The yearly choice did not help.** Since 2012 the middle one of the 75 versions has a Sharpe of 0.87, the chain 0.64. All 75 in equal parts: 7.4% a year, 1.05, fall 7.5% from 2009, and 6.5%, 0.94 from 2012. But they
  lost 14.4% in 2008, their fall since July 2006 is 22%, and I looked at this after seeing the result, so it is an idea to test on new days, not a claim.
- **The cap was added after the uncapped book failed on 2008**, so no year tests the cap blind. A one-day doubling of UVXY costs 5% of the account at the 5% cap; its worst close was +66% (5 February 2018).
- **Small accounts:** a slice is 0.2% of the account, 200 dollars a day on 100,000. Under about 10,000 dollars a slice may be less than one share.

## On paper
Fine as a small moonshot. The 2027 version (VIX over 25 and under 0.95 x VIX3M, 252 sessions, cap 5%) has traded 2021 to 2026 in the chain. Today VIX is 15.7, so it will hold bills until the next scare, perhaps for
years: judge it by scares and not by months.

Code: `fetch.py`, `rebuild.py` (mine, before reading), `run1.py` to `run7.py`; outputs in `data/*.txt`.
