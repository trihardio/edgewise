# Round 21, IDX fast strength: report (2026-12-24)

## Verdict
**One change worth making, no new bet.** The IDX Vote Book with a third group of voters and a buy clock ("Vote Book Plus") made **42.7% a year with a worst fall of 17.7%** (Sharpe 2.55), 2011 to
21 December 2026, after costs. The Vote Book on the same days and in the same engine: 40.6%, 17.8%, 2.31. It correlates 0.94 with the Vote Book: run it **in its place**, not beside it.
**The 20-session strength itself is not the source of the gain.** The same voters built on yearly strength give almost the same result (last table). As a stand-alone book fast strength survives its
costs (37.3% a year, Sharpe 1.98, fall 19.6%) but is weaker than the Vote Book, and matches the old Leaders chain at 0.71 a day.

Base: round 20's targets with the overwritten price file repaired by the reviewer (`review_idx_improve/labfix`). His own rebuild of the Vote Book gives 38.7% a year and a 22.2% fall, so expect about two points less and a deeper fall here too.

## The fact
Strongest fifth by 20-session return, five sessions from the next close, by the state of the market (breadth ranked in its own three years), 2008-26, before costs:

| | worst | 2 | 3 | 4 | best |
|---|---|---|---|---|---|
| Fast names | -0.3% | +0.4% | +0.5% | +1.2% | +1.7% (t 4.7) |
| All tradable names | -0.2% | +0.1% | -0.1% | +0.6% | +0.8% |
| Fast and wanted by the Vote Book | +0.4% | +0.7% | +1.2% | +1.9% | +2.3% |
| Wanted, not fast | +0.5% | +0.6% | +0.4% | +0.9% | +0.9% |

## The rule
1. **Vote Book targets** as in round 20, no stock over 10%.
2. **Fast voters.** 2,592 rules, each with its own account. Buy: tradable list, over the 50-day average, top 20 or 10% by one of six scores (10, 20 or 40-session return, 5-day mean of the 20-session return, 20-session return over
   60-day volatility, mean rank of 20 sessions, 60 sessions and nearness to the high), within 5% of the 250-session high (also with a tick under 0.7%) or within 15%; market state none, over 0.4 or 0.6 (state = 5-day mean breadth ranked in its last 729
   sessions). Sell 2, 2.5 or 3 ATR22 under the 22-session high close, stop 5 ATR14. 5, 10, 15 or 20 names. Buys daily or every fifth session. Each January the 40 with the best Sharpe over bills on earlier years vote,
   run with new buys sized 0.75 + 2 x (breadth - 0.40), held between 0.75 and 1.25. Average their weights, drop under 1%, multiply by 1.25, cap the total at 100%.
3. **Join.** Fast share f of 0, 15, 25, 35 and 50%, the rest Vote Book.
4. **Buy clock.** For each f, four versions: no wait; a target rising by over 1% waits until the stock closes up, at most 5 or 10 sessions; or until it closes up and is in the top 20% of all stocks by 20 sessions, at most 10. Sales never wait.
5. **The average of all 20 versions** is the target. Nothing in the join is chosen. Trade at the next open when over 1% of equity away; the rest as in the Vote Book. 17.5 names, 65% invested, turnover 9.7 times a year (Vote Book 11.4).

## Rolling yearly table, %
| | a year | Sharpe | fall | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Vote Book | 40.6 | 2.31 | 17.8 | 28 | 98 | 16 | 7 | -3 | 66 | 20 | 8 | 23 | 16 | 215 | 18 | 18 | 29 | 280 | 12 |
| **Vote Book Plus** | 42.7 | 2.55 | 17.7 | 28 | 86 | 19 | 11 | 2 | 68 | 20 | 15 | 22 | 16 | 241 | 10 | 20 | 24 | 288 | 28 |
| Plus at 2x costs (Vote Book 29.1, 1.75, 27.2) | 32.7 | 2.04 | 22.8 | 18 | 73 | 11 | 2 | -5 | 55 | 8 | 8 | 14 | 9 | 214 | 2 | 14 | 18 | 258 | 18 |
| Fast vote book alone | 37.3 | 1.98 | 19.6 | 25 | 64 | 22 | 17 | 11 | 45 | 0 | 9 | 10 | 10 | 243 | -5 | 25 | 6 | 272 | 57 |

Share and clock picked each January instead of averaged, 2013-26: 40.9%, Sharpe 2.46, fall 18.7%, against 38.1%, 2.22, 17.8%. At the Vote Book's volatility Plus makes 45.4% with a fall of 18.8%.
Without 2025: 33.4% against 31.4%. Without 2021 and 2025: 24.7% against 23.5%. Sharpe is higher in all four periods (+0.17, +0.16, +0.09, +0.48), but 2012, 2022 and 2024 were worse.

## Luck and controls (Sharpe over bills, 2011-26)
| Vote Book | clocks only | fast voters only | **both** | random names from the fast lists, with clocks | lists ranked by yearly strength | grid rebuilt on yearly strength |
|---|---|---|---|---|---|---|
| 2.03 | 2.12 | 2.16 | **2.25** | 2.10 (best of 12: 2.15) | 2.22 | 2.20 |

- Gain in 3,000 block draws: +0.22 Sharpe, 5% to 95% +0.07 to +0.37. In return the edge is 2 points a year at unchanged size.
- Clock: 60 random waits of the same frequency gave -0.03 (best +0.03); the real one +0.07.
- 20 runs with one stock-week in ten not buyable: Plus better in all 20. One session late 39.1% against 38.4%. Only names over Rp 3 bn a day 26.8% against 23.5%. Without its 20 best names 22.6%.
- Everything after two dates scrambled: no target before them moved (Vote Book targets taken as given).
- 1,397 entry days, 2,066 trades, 33% win, median trade -3.1%.

## What failed
- Tilting the Vote Book to its fast names: 31% to 41% at equal risk against 40.6%. Fast names in its idle money: Sharpe over bills 1.85 to 1.97 against 2.03.
- Waiting for a dip before buying: 25% to 36% a year against 40.6%. Holding sales back while a stock is fast: deeper falls (20% to 26%), no return.
- Fill moment: strong names gain 0.43% overnight and 0.41% from open to day average, then lose 0.38% to the close. Even so, day average, close or same-day closing auction (an upper bound) change the book by -4.5 to +1 point.
- Tick size: nothing between names (t 0.2), but it is the bill: the fast book makes 46.4% at no ticks, 41.9% at half a tick, 37.3% at one.
- Rising value per trade: +4.7% over 20 sessions inside the fast list (t 1.9, 2020-26), but as a wait or a tilt it lowered the Vote Book. The up-day clock inside single Leaders rules: Sharpe -0.19 to +0.04.
- Neural Three buying only fast names that closed up: 57.5% against 45.1% on one weekday; over five weekdays and two scores the gain is -0.02 to +0.16. Not claimed.

## What could break it
- I dropped weaker exits (rank, 50-day average) after a full-history table of 640 versions. Only the voters are chosen forward.
- Before 2020 prices hold today's survivors only. 2021 and 2025 carry most of the return. The gain is small: a year or two on paper will not separate it from the Vote Book.
- A 4% trading band looked better at 2x costs (33.7%, fall 15.9%), seen after the fact, so not used.

## Tier, live source, trials
**WIN as a change to the IDX Vote Book.** Feeds: the exchange's daily summary the app already saves. No new data. New voters each January. Targets on 21 December (breadth 17%): BSSR 8.2%, BIKE 5.9%, ASGR 4.8%, 33% in all.
Versions: 4,186 in `trials.csv`, random runs not counted. Run: `build.py`, `c2.py`, `final.py`, `h1.py` through `./r.sh name`; facts `a1.py`, `a2.py`; dead ends `b1.py` to `b4.py`, `c1.py`, `c3.py`, `c4.py`, `d1.py`, `e1.py`, `g1.py`.

## A fault of mine
A file-name clash made `c4.py` run round 20's `c2.py`, which re-saved five arrays in `round20/idx_improve/data` (`W_vote`, `W_L_voters_only`, `W_N_voters_only`, `W_plain_L_only_no_overlay`, `W_plain_N_only_no_overlay`) with the
repaired price, 1.0 to 1.4% of cells changed. The originals are rebuilt in `data/r20_regen/` (their printout equals round 20's `out/c2.txt`). I did not copy them back, because that folder is read-only for labs.
