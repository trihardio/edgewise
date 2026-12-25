# Review of lab crash_guard: half off the exchanges, both coin books netted (25 December 2026)

**Verdict: WEAKER. The gain is there and rebuilds, but about half of it is bookkeeping, and the safety claim at 2x fails: the lab measured Flow Book without its volatility scaling. At 2x keep 60% on the exchanges, not 50%. At 1x the rule holds as written.**

I read the lab's report first, then wrote my own weights, crash readings, daily ledger and three-year paths before opening its code. The paths build on the round 22 reviewer's `own.py`. Six book series, plan table and January weights are round 22's. The minute bars and the lean stand-in before November 2023 are the lab's files; on 10 October 2025 its minute bars match the daily bars of round 17 exactly.

| | Lab | Rebuilt |
|---|---|---|
| 1x with the rule: a year / Sharpe / worst fall / double costs | 45.4 / 4.19 / 8.5 / 36.8% | 45.1 / 4.18 / 8.5 / 36.6% (44.5% without the rule) |
| 2x with the rule, the same | 62.1 / 4.12 / 9.5 / 50.4% | 62.0 / 4.10 / 9.5 / 50.3% (61.1% without) |
| 10 October 2025 at 1x: added up / netted / shorts gone / real path / close | 25.7 / 21.3 / 19.8 / 1.4 / +2.4% | 26.6 / 22.0 / 20.5 / 1.5 / +2.4% |
| Added at the same fall, 1x | +2.4 | +2.8 to +2.9; **+2.2 to +2.3 against an account that nets anyway** |
| Added at the same fall, 2x | +2.8 | +3.5 to +3.6; **+1.7 to +1.9 against an account that nets anyway** |
| 2x plan and bad case | 18.0 to 19.3, 34.6 to 31.6% | 18.1 to 19.6, 34.5 to 30.6% |

By year at 1x, rebuilt: +19, +30, +34, +112, +42. Without 2025: 31.7%. Real bill rates instead of a flat 3.6%: 45.2%.

## What is wrong
1. **The lab's Flow Book is not the one that runs.** `b2.py` loads `flow_w.parquet`, the weights before the scaling to 15% volatility. The paper book (`src/lemma/forwardtest/flow_v2.py`) scales them, up to 3 times. The factor was 1.06 on 10 October 2025, so that day looks right, but up to 1.85 in 2025.
   - "No liquidation on any of 214 days times 30 minutes" at 2x: my code gives 0% with the lab's weights and **8.9% of days** with the live ones (all in July and August 2025; 1.1% of 2022 to 2026). At 2.5x it is 29% of days in that window, not 6%.
   - The worst need at 2x is 57% of the crypto money. With 60% on the exchanges no day fails.
   - "The most needed before October 2024 was 37%" becomes 43% (12 March 2020, Flow alone, few coins, before the book's own test starts), or 27% from 2021 on. The real path of 13 March 2020 needed 48%.
2. **Netting is mostly not a change.** Round 22 already puts half of each book on each exchange. Two books in one account of an exchange net by themselves; round 22 only added their losses up on paper. That is 1.6 to 1.7 of the points at 2x. It is a real gain only if the books would otherwise sit in separate accounts.
3. **It overlaps with lab one_account** (spare coin money in bills, reviewed today, +1.1 steady and +0.5 aggressive). Same money, same bills. Do not add the two gains.

## Repaired rule at 2x
60% on the exchanges, 40% in bills. Crash losses drawn from the live book's size on each day of 2024 to 2026: plan 18.0 to 19.3%, bad case 35.6 to 32.2%, **+2.9 against the books added up, +1.2 against a netted account** (+1.9 and +1.1 at double costs). Or keep half, and more when a quarter of the positions is more than half: that is so on 21% of days, and no day fails.

## What held
- No top-up problem: 1.6 transfers a year at 2x, the balance never under 47% of the crypto money with half as target, money taking three days. $25 a transfer on a $50,000 account costs 0.2 points at 2x.
- Without interest +2.5 against books added up. Bills at 2.5% after tax and fees: +1.4 against a netted account. If no exchange ever fails: +0.9. Half the edge: +1.3.
- Crash every five years: 15.1 / 40.3 becomes 17.1 / 35.5%.
- No future data: the rule uses none, and bill rates two days late change nothing.
- Netted positions were 0.81 to 0.91 of the two books added up in each quarter since July 2024, so the keep line of 0.92 cannot fail and tests nothing.

## What to know
- The gain rests on an assumed crash (one in ten years) and an assumed failure rate of exchanges (1.5% a year). Tested returns gain only the interest: 0.6 to 0.9 points a year.
- Half of each book on two exchanges is not fully possible: Bybit lists 86 to 93% of the positions, OKX 76 to 87%.
- Positions are 3.3 dollars for each dollar on the exchange at 2x with half there, 5.7 at most.

## Not checked
Real margin tables, tax, a real transfer from broker to exchange, the lab's stop, cap and put tests, and its other 40 crash days beyond the money needed on them.

Code: `lib.py`, `c1.py` to `c4.py` (crash losses), `sim.py`, `p1.py`, `p2.py` (paths), `t1.py` (tested days), `t2.py` (listings, share needed). Run with `run.sh`. Output in `data/`.
