# Machine learning on crypto, round 19 (2026-12-22)

**Two books survive.** Main numbers use gross 1 (half long, half short) after costs and funding. Each 1 January the versions are picked on earlier returns only.

| | Tier | CAGR | Sharpe | Max DD | 2022 | 2023 | 2024 | 2025 | 2026 to Nov | Dec 1-21 |
|---|---|---|---|---|---|---|---|---|---|---|
| **ML book** (learned long/short) | WIN, with a warning | **17.0%** | 1.61 | 14.0% | +32 | +7 | +7 | +20 | +20 | not read |
| **Winner picker** (small coins, market shorted) | MOONSHOT | **24.6%** | 1.73 | 12.9% | +13 | +3 | +14 | +29 | +71 | **-6.9%** |
| Flow Book machine, for comparison | | 31.8% | 1.87 | 14.7% | +5 | +35 | +43 | +48 | +30 | |
| A third in each | | 24.9% | 2.69 | 5.5% | +17 | +15 | +21 | +33 | +40 | |

Their value is that they move apart: correlation to the Flow Book machine is 0.29 (ML book) and -0.02 (picker).
**The warning:** I settled on these model types after seeing 2022-26. For the ML book, letting the yearly choice also pick from the 69 weaker models I tried
first gives only 5 to 8% a year (Sharpe 0.57 to 0.84). Expect less than the table, and start on paper.

## ML book
- Coins ranked 1 to 200 by volume, 30+ days old, in eight overlapping rank slices. 58 facts a coin at 00:00 UTC as ranks: buying, funding, premium, returns,
  volatility, volume, age, spot flow. Each fact is a small book (rank / volatility, dollar neutral) held 7, 14 or 28 days.
- Each quarter those books are mixed on their own past returns, shrunk hard: 5 linear mixes and 3 mixes of 3,000 random curved combinations.
  That makes 192 versions. Position cap 5%. Each year: equal shares of the 20 best past Sharpes.
- 2x costs 10.3%. Without its best year 13.6%. One day late 15.5%. At a 15% volatility target: 25.3% a year, drawdown 15.7%.
- Average of all 192, nothing picked: 23.9%, Sharpe 1.94, drawdown 10.9%. That average lost 0.7% on December 1-21 (market -12.9%).
- 200 random books built the same way: mean Sharpe -0.51, best 1.40. Bitcoin at 15% volatility: 5.6% a year.

## Winner picker
- Small boosted trees estimate each coin's chance of gaining over 30% (or touching +100%) in 14 days, its average gain, and that chance minus the chance of losing 30%.
  Inputs: the same facts, 17 raw levels, 13 market-state numbers. Refit each quarter, three seeds.
- Hold the best 10 or 30 of ranks 101-300 or 1-300 for 7, 14 or 28 days, and short the top 100 equally for the same amount. That makes 48 versions; each year the 10 best past Sharpes.
- 2x costs 19.9%. Alts at 0.5% a side: 14.0%. Without its best year 14.5%. One day late 23.6%. Average of all 48: 33.7%, Sharpe 2.04, drawdown 13.2%.
- 150 random picks of 20 small coins with the same hedge: mean Sharpe 0.43, best 1.07. **Simply buying the 20 most volatile small coins made 34.8% at Sharpe 1.66,** so
  most of the edge may be "small and wild", not the trees.
- **December, read once after `FREEZE_picker.txt`: -6.9% (average of 48: -8.3%).** Only 0.5% of earlier 21-day windows were that bad. LYNUSDT alone cost the average version's long side 9.9%.
  With December included the yearly choice makes 22.5% a year.
- Profit comes from a few explosions. Daily gains capped at +50%: the average falls from 33.7% to 13.3%. Longs only, unhedged: 13% a year with an 80% drawdown.
- Bought and left alone for 14 days instead of trimmed daily: same return (35.8%), but Sharpe 1.35.

## Leverage (not an edge)
ML book average at a 15% target, doubled: 73% a year, drawdown 30%. Picker yearly choice, doubled: 52.5% a year, drawdown 25%. For the doubled picker average with half the edge, the chance
of a drawdown over 50% within 3 years is about 10%, and of ending below half about 1%.

## What could break them
- Nearly all of the ML book's dollar profit is on the short side, because alts fell, and 44% of the average version's profit is funding.
- The ML book holds about 190 names and the picker about 160 longs plus 100 shorts in the average version: about $10,000 or more. Market impact, order-size limits and forced deleveraging are not modelled.
- The picker trades coins with a median day near $14m, and pumps there can end in delisting.

## Faults found
**Positioning data gives away the future outside the top 100.** Open interest and long/short files on disk exist mostly for coins that were, or soon would be, in the
top 100. At rank 200-300, "has data" alone meant +22% in the next 14 days, against -1.3% without. Trees found it: Sharpe 4.5, and 0.03 once those facts were removed.
Flow Book v2 is not affected (1.90 either way). Any lab using these files past rank 100 should check.

## Dead ends
Trees, forests and ridge forecasts on the top 100 (Sharpe 0.0 to 1.1), a small neural net (0.8 to 1.3), 8-hour decisions (hourly facts earn no more at 8 hours than at 7 days before
costs; 0.67 at best after), risk-model books (1.23 at best against 1.34 plain), trees long/short on ranks 101-300 (-0.3 to 0.1), long-only pickers in the top 100 (-46% to -17% a year). In the top 100
the learned mix adds nothing to the Flow Book (alpha t -0.1).

## Files
ML book: `build_wide.py`, `menu.py`, `final.py`, `claim.py`, `checks.py`, `luck.py`, `family.py`. Picker: `pick.py`, `pick2.py`, `pick3.py`, `pick4.py`, `pick5.py`. December: `fetch_dec.py`, `dec.py`.
Returns: `returns_ml_chooser_gross1.csv` and `returns_ml_picker_chooser_gross1.csv` (the claims), plus the `average` versions. The first December read missed coins below rank 260; I fetched them and
reran it (picker choice -4.9% before, -6.9% after). 926 rows in `trials.csv`, plus 45 deleted reruns. Needs lightgbm and scikit-learn in `data/pylib` (not in git).
