# Review of lab day_overlays (round 23, 25 December 2026)

| Claim | Verdict | Lab | Mine |
|---|---|---|---|
| Day Picks, all US names | **HOLDS**, as a moonshot only | 9.2% a year, Sharpe 1.04, fall 13.2%; 3.9% at 2x costs | Mean of five draws 9.2%, 0.97; 2.8% at 2x. Saved file: 9.1%, 0.96, fall 16.6%, 2.5% at 2x |
| Fix Clock at 3x | **WEAKER** | 4.75%, 0.95, 14.3% | Same rule with the broker's smallest fee on every order: 2.5%, 0.51, 20.6%. Without the month-end leg: **3.8%, 0.86, 10.8%** |
| Keep 8% of the US money free | **HOLDS** | short of margin on 6 / 6 / 158 days without it, 0 with it | 6 / 6 / 151 and 0 |

This was not a blind review everywhere. I read the lab's report and notes first, and opened its code after my first Day Picks run. The day2 models are round 22's review models, not refitted.
"What it adds" uses the portfolio lab's simulator (`base23.py`) with my own overlays and margin arithmetic. It is not a second simulator.

## Day Picks
First run, before I read the lab's code: 8.0% a year on average over five draws, Sharpe 0.86. Most of the gap was the small-order fee. I charged 35 cents on top of 0.05% on every order; the lab charges only what 35 cents takes above 0.35 cents a share.
With its fee: 9.3%, 0.99, correlation with its file 0.91. I did not trace the rest. The lab picks its versions in January with the small-order fee in, and mine leaves it out there.

- **Added planned points, five draws:** steady +3.0 +5.0 +1.9 +4.3 +4.8 (mean 3.8), aggressive +3.2 +4.8 +2.0 +4.4 +4.6 (mean 3.8). At 2x costs -1.8 to 0.0. Tested gain -0.8 to +2.5, t at most 1.4: noise, as the lab says.
- **By year, mean of draws, 2015 to 2026:** 8, 7, 4, 17, -1, 16, 6, 6, 1, 31, 26, -4. Without 2024 and 2025 5.7% a year. The last 250 sessions ran at about -3.5% a year.
- **Dead names are still missing before 2021.** Since 2021 about 1.4% of the picks vanish within a year, and they lose 100 bps (longs) and 176 bps (shorts) each. In 2015 to 2020 the share is 0.0 to 0.3%, because the price table hardly holds companies that died then. With the same share charged there: 8.7% a year, 0.92 on average.
- **Today's exchange list** decides which half a name is in. One pooled universe instead: 9.6%, 0.94.
- **Floor and cap** were seen on all years. Floors of 0, 1.35, 2.7 and 4%: Sharpe 0.80, 1.01, 0.99, 0.80. Without cap and buy-back 1.03. The result does not hang on them.
- **A short held through the day's high** in place of the buy-back at +87.5%: 7.7%, 0.74.
- **2x costs with the auction loss doubled too:** 0.9%, 0.14. The lab leaves that loss at 1x.
- **The smallest fee on the SPY order** was not charged. It costs 0.1 to 0.2 points a year and is in my file.
- **Real opening prints,** Nasdaq names, 150 days, about half of the picks have one: +6 to +11 bp a day, t 1.6 to 2.9, +1 to +6 without the best five days. The auction loss charged is enough there. The prints on disk are of names already near the top at the open, so this check flatters.
- Longs earn nothing since 2022 (-1.2 to +0.2% a year).
- Not checked: NYSE opening auctions, whether the shorts could be borrowed, a free 09:27 price feed.

## Fix Clock at 3x
The 1x series of its first review comes back to the last digit, and so does the lab's 4.75%.
**Fault: 0.5 bp a trading day is right for the Tokyo legs (0.44) and far too little on month-end days (3.75).** The month-end leg trades four pairs in up to eight versions: about 26 orders a day of $5,500 to $28,000, on 24 days a year. At $2 an order (the lab's own assumption) all legs together need 1.26 bp a trading day on $37,000 of US money.

| 3x, 2009 to 11 December 2026 | A year | Sharpe | Fall | 2x costs | Adds steady / aggressive / moonshot | Tested gain |
|---|---|---|---|---|---|---|
| Lab's fee | 4.7% | 0.95 | 14.3% | -1.8% (lab) | +2.4 / +2.7 / +2.6 | +2.0 to +2.6 (t 2.2 to 2.8) |
| Smallest fee on every order, all legs | 2.5% | 0.51 | 20.6% | -5.9% | +1.6 / +1.9 / +1.8 | +1.2 to +1.7 (t 1.3 to 1.9) |
| **The same, no month-end leg** | **3.8%** | **0.86** | **10.8%** | -1.2% | **+1.6 / +2.0 / +1.9** | +1.5 to +2.0 (t 1.7 to 2.3) |

- Leaving out the month-end leg is my repair, made after seeing its cost. On days with both legs the Tokyo fee is an average, not a count.
- The month-end leg also trades in the New York morning, when the day half is on. At 5% currency margin there is room for both and the 8% on 59% of month-end days (moonshot 32%).
- With US money of $74,000 the extra fee of all legs is 0.44 bp a trading day, with $185,000 0.11. The leg can come back when the account is larger.
- The lab's drop rule (-9% from the top) is tighter than the worst fall in the test of either form. Since 2017 the Tokyo legs fell 4.1% at most.
- Not checked: the currency margin rate, the $2, and whether one account may hold both.

## Keep 8% free
Steady account with the rule: 53.7% a year tested, Sharpe 4.73, fall 6.1%, 44.7% at 2x costs; correlation with the lab's file 1.000. The rule adds 0.0 / 0.0 / -0.4 planned points.

| Kept free | Steady and aggressive, days short: real losses, the lab's bound, twice the bound | Moonshot |
|---|---|---|
| 0% | 6, 16, 26 of 1,296 | 151, 292, 327 |
| 4% | 0, 0, 5 | 0, 2, 46 |
| 8% | 0, 0, 1 | 0, 0, 1 |
| 12% | 0, 0, 0 | 0, 0, 0 |

151 against 158 days: I use each January's weights, the lab uses the newest weights for all years. Twice the bound stands for a deeper fall inside the day than at the close; no minute prices were used.
The 53.7% is the portfolio lab's account, not a result of this rule. That lab's reviewer corrected the account to 49.5% tested and 16.9% planned.

## Files
`score.py` (picks), `book.py` (first run), `attack.py`, `vanish.py`, `tick.py`, `orders.py` (Fix Clock orders), `pf.py margin|picks|fix`, `extra.py`, `dd.py`.
Corrected returns: `returns_day_picks_corrected.csv` (draw nearest the mean), `returns_fix_clock_3x_tokyo_only.csv`.
