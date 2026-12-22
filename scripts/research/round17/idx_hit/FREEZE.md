# Freeze, IDX hit-rate lab (2026-12-22, before any bar from 2020 on was loaded by this lab)

Code hash (idx/lib.py, idx/book.py, idx/v10.py, sim.py, sig.py, part.py, rule.py, sealed.py): 16e8a8ea92320244d61f784537751a0c7c633f98c0946f3baca08ac3aa4ee800

## Rules (rule.py)
Tier: stocks trading Rp 1 bn a day or more (20-day average), price Rp 60 or more, traded on 90% of the last 20 sessions. Market gate: IHSG above its
200-day average and the 50-day above the 200-day. Both rules skip a stock whose target cannot clear the round trip (2 ATR under fees plus two ticks).
- **A, calm breakout.** Close above the highest close of the prior 250 sessions; ATR(14)% in the lower two thirds of its own last 250 sessions.
- **B, market dip, calm leader.** First close with IHSG at least 2% under its 5-session high; stock in the top fifth of the tier by 12-month return over
  volatility; the same ATR condition.
- **Trade, both.** Buy the next open. Stop 6 ATR under the fill. Sell a third at +2.5 ATR, then the stop of the rest goes to full cost. Sell what
  is left at the open after 120 sessions. One position a stock.

## Design numbers, entries 2005-2019, 1x costs (607 versions logged before this freeze)
| | trades a year | win | break-even | net a trade | p5 (days) | net at 2x | account (1% risk, 3 a sector) |
|---|---|---|---|---|---|---|---|
| A | 87 | 75.3% | 60.9% | +4.29% | +3.03 | +2.79 | 15.1% a year, Sharpe 1.11, drawdown 24.0% |
| B | 35 | 74.8% | 54.5% | +7.59% | +4.43 | +6.03 | 10.7% a year, Sharpe 1.14, drawdown 23.3% |
Chosen on odd quarters: A 76.2% / +4.12, B 74.6% / +6.43. Even quarters: A 73.9% / +4.53, B 74.9% / +8.66.
Expected on sealed: lower. A made about +2% a trade in 2013-2019 against +7% in 2005-2012, and the design panel holds only stocks that still trade. My guess: A +1% to
+2%, B +2% to +5%, wins 66-72%.

## Pass rule, each rule alone, entries 2020-01-01 to 2026-12-11, read once
1. Win rate at least 65% (60% to 65% = floor only, reported as such).
2. Net mean a trade above 0 at 1x with the day-clustered 5th percentile above 0.
3. Net mean above 0 at 2x costs.
4. At least 25 trades a year.
5. Beats its control on net a trade (A: random tier stock above its 200-day average, same days; B: the same leaders on random gate-open days).
6. Account at 1% risk, 20% a position, 3 a sector: drawdown within 25%, profit factor 1.3 or more.
All six = passed. 1 to 4 = the owner's target met but not passed. Anything less = failed, reported as failed.

## Not clean
Earlier labs read 2020-26 for other rules. v10 was tuned on 2018-26, and rule A keeps two of v10's conditions (new 250-day high, calm ATR) and both rules use its gate, so the sealed
years are partly training years for A. B's trigger and ranking and the exits are new, but the gate and the ATR condition are not.
