# Route tree, IDX hit-rate lab (written 2026-12-22, before any route was run)

Target for a rule: win rate at least 65% (floor 60%), net mean a trade above 0 at 1x cost with the day-clustered 5th
percentile above 0, positive at 2x cost, at least 25 trades a year. At most 3 entry conditions and one market gate.
Universe (not counted as a condition): the first lab's tiers, 20-day average value Rp 5 bn or more, or 1 bn or more.

What is known before starting: a round trip costs about 1.4% in the 5 bn tier; no daily fact beats the tier by 0.7% over 5
sessions; unconditional dip buying loses on IDX; every earlier change that raised the win rate cut the return. So a high
win rate has to come from time spent in stocks that drift up (leaders, gate open) with the exit resting above the price,
and the average hold must be long enough for the drift to pay the round trip.

Fill model, all routes: decide at the close, buy the next open (one tick slippage, 0.15%). A target is a resting sell: it
fills only when the high trades one tick through it, never on the entry day (before 2015 the open is a copy of the close, so
the entry-day high came before the fill). Stop: touched level, or the open when it gaps; the stop is checked before the
target on the same day. All other exits: next open. Every leg pays one tick, the target leg too. No sale on a bar locked at
the lower limit. One position a stock at a time.

| # | Route | Who loses | Kill rule (1x costs) |
|---|---|---|---|
| 1 | Pullback in a leader: 3-month momentum in the top part of the tier, close above the 200-day average, 2 to 4 falling closes or a drop of 1+ ATR from the 5-day high; gate open; sell on strength | the holder of a winner who takes profit after a few red days | no version with win at least 60%, net above 0 and 25 a year in odd quarters that keeps both above in even quarters; or the pullback adds nothing over random entries in the same leaders on the same gate |
| 2 | v10 entry, exits shaped for hit rate: full or part sale at 0.5 to 6 ATR or a fixed %, stop to entry, time stop | the breakout seller at the old high | none as research (the whole curve is asked for); as a rule: same as route 1 |
| 3 | One-day or three-day crash in a stock trading Rp 20 bn a day, breadth not collapsing | margin calls, forced sellers | mean net at or below 0 in odd or even at every horizon 3 to 20 |
| 4 | Harvest the drift: buy the strongest names on a schedule with no pullback trigger, resting sell above, wide stop | capital that arrives slowly | same as route 1 |
| 5 | Dividend: (a) run-up before the anniversary of last year's ex-date in high-yield stocks; (b) buy after the ex-date fall | dividend hunters who must own it by the cum-date, and who dump it after | mean net at or below 0 in odd or even |
| 6 | Market pullback, not stock pullback: IHSG falls 2 to 4 sessions while in its bull label, buy the leaders | foreign programme sellers who hit everything at once | as route 1; also under 15 separate entry weeks a half |

Order: 1, 4 (its control), 2, 3, 6, 5. Design = entries 2005-01-01 to 2019-12-31. Choose on odd quarters (1, 3), check on even (2, 4).
At most 2 rules frozen. Sealed = 2020-01-01 to 2026-12-11, one read. Earlier labs read those years for other rules, and v10
was tuned on 2018-2026, so for anything built on v10's entry the sealed years are not clean.

## Added after routes 1 and 2 (before running 2b and 4)
- Route 1: dead by its rule. 240 versions, 1 above the floor in both halves (net 0.6% against 2x cost -0.9%); 3 to 4 falling closes in a leader do
  bounce, +0.6% to +1.7% over 5 sessions, but the round trip costs 1.4%. Back to the fork.
- Route 2 is alive: v10's entry keeps enough drift that a wide stop (5 ATR) and a sale at 3 to 4 ATR, or half at 2 ATR with the stop of the rest
  at cost, gives 65-72% wins with net +2.2% in both halves.
- Fork 2b: v10 has five entry conditions; the brief allows three. Which of them carry the edge? Any set of at most 3 that includes the new
  250-day high, three exits. Kill rule: win under 65%, or net under 1.0%, or 2x cost at or below 0, or p5 at or below 0, in odd; then the even
  quarters must keep win at least 62% and net above 0.5%. More trades a year breaks ties.
- Route 4 then uses the same exits on leaders bought on a weekly schedule: shows if the breakout matters at all.

## Added after 2b, 2c and 4 (before routes 3, 6, 5)
- 2b: two conditions carry it: a close at a new 250-day high, and ATR% in the lower two thirds of the stock's own year. Half at +2 ATR, 5 ATR stop,
  stop of the rest to cost. 2c: every neighbour stays above 60% wins and above zero; the simplest one (next open, no trailing exit, 120 sessions)
  is as good as any.
- 4: leaders bought weekly with the same exits also win 68-72%, but random same-day tier stocks do too (68.7%, +0.9%), so the exit makes the
  win rate and the entry makes the money: the breakout adds 7 points of wins and 1.7% a trade over random stocks bought the same day.

## Added after routes 3, 6, 5
- 3: dead. Falls of 7-18% in big stocks: odd quarters are negative at 20 sessions in all 21 cells, and only 2 of 42 exits are above zero in odd (+0.2% at best); the falling stock keeps falling.
- 6: the best route. IHSG 2% under its 5-session high while its bull label holds, buy calm leaders: 73-75% wins against a break-even of 57%, net +5% a trade in
  both halves; the same leaders bought on any week make +2.8%. Every neighbour (rank, threshold, stop, hold of 60+) stays above zero in both halves. The quick
  exit (2 ATR in 20 sessions) loses: the rebound itself does not pay the round trip, the later run does.
- 5: set aside. The quick exit loses. With the slow exit the run-up in 2%+ payers nets +1.8% in both halves (ungated), so the kill rule did not strictly fire, but random stocks
  with that exit net about +0.9%; after the ex-date about zero.
- Freeze: A = 2b/2c (breakout) and B = route 6, one shared exit, no tuning per rule.

## Outcome after the one read (2020-01-01 to 2026-12-11)
A: 69.2% wins, +6.70% a trade, items 1 to 5 met, item 6 missed (account drawdown 26.1% against 25%): not passed. B: 67.5% wins, +7.30%, all six items met, on 36 entry days.
