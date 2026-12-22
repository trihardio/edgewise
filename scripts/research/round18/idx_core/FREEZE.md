# Freeze, IDX core lab (2026-12-22, before any 2020-2026 bar was used for a layer)

**Contamination.** v10, Alt v4 and Calm v5 were tuned on 2018-2026 and read on 2009-2017, so the parents' own level on 2020-26 is
their training score. The layers were chosen on 2005-2019 only. Residual momentum was one of six ranks in round 17's Leaders Book,
which was read on 2020-26; its own effect there was never reported. Shock cuts and residual-momentum sizing are new on this window.

Parents unchanged: stocks trading Rp 1 bn a day or more, Rp 100 m account, 1% risk, 20% a position, cash only, no open-risk cap
(as round 17). All figures are medians of 15 same-day-order seeds.

**F1, risk layer.** (a) Size: residual momentum = sum of the stock's daily returns minus beta (250 days) times IHSG over sessions t-251 to
t-21, over its 250-day volatility. Percentile q among the same rule's earlier signals (full size until 60 exist). Risk = 1% x (0.25 + 0.75 q).
(b) Shock cut: at a close where IHSG fell more than 3% that day or more than 5% over 5 sessions, sell half of every holding at the next
open, once per holding. Entries are not blocked.
**F2.** F1 plus one second unit: when the close is 2R above entry (6 ATR) and the trailing line is above the entry price, buy at the next
open; size at most the first unit, at most 1% of equity between price and the trailing line, position at most 20%; stop to the entry price.

**Pass items, on v10, 1 bn tier, 2020-01-01 to 2026-12-11** (all must hold):
1. Sharpe at least 0.15 above unlayered v10, or drawdown at least a fifth smaller with yearly return at least 95% of v10's.
2. Sharpe at least 0.8, drawdown at most 25%, yearly return positive at 2x costs. 3. Two thirds of years positive (5 of 7).
4. Positive without the best 10 days. 5. Sharpe above the unlayered parent on at least one of Alt v4 and Calm v5.
6. F1: Sharpe above the 95th percentile of 200 shuffles of its own sizes. (F2 uses the same sizes; read item 6 from F1.)
7. Exchange's own data from 2022-12, delisted stocks included: v10's Sharpe with the layer not below v10 without it.

**Second reading, no pass or fail (Rassam's 1R target).** Mean R by percentile q, one trade per signal. Design: q at least 0.9 gives
v10 +1.09R (66 trades), Calm +1.19R (53), Alt +0.66R (55); q below 0.5 gives about zero or less on v10. Expected: rising with q.

Versions before this freeze: 42 account layers x 3 parents (versions_a1.csv, versions.csv), 3 map tables. No version after it may be adopted.
Code hash (lib18.py + layers.py + sealed.py): 4e4e21d135529677052a316307028096de996636668b653fa14c21f7fcbf17b3
