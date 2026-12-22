# FREEZE: IDX Leaders Book v1 (2026-12-22, before any bar from 2020 on was loaded by this lab)

Code hash (lib, book, rule, v10, a2_bench, sealed): `8ca3ce1ba7dd1fcb60b3ca38a64e570a6db30c97fa95b811628cf826921134c4`

**Rule.** Universe: IDX stocks with a 20-session average traded value of at least Rp 1 bn, traded on 90% of the last 20
sessions, 60 sessions of history, price at least Rp 60, ATR(20) at least 0.5% of price, 12 months of prices. Score = plain
average of six percentile ranks in that universe: 63-session return; 252-session return over 250-session daily volatility;
close over the 250-session high; 5-day traded value over the 60 days before; 12-month return left after market beta,
skipping the last month, over volatility; trailing-12-month dividend yield (missing = 0.4).
Look once a week, at the close of the week's last session. Buy at the next open: the best names until 10 are held, at most 3
of one industry, only from the best 20 (30 with the industry limit). Sell at the next open: a name whose rank falls below 25
(weekly), or whose close is 4 x ATR(20)-at-entry under its highest close since entry (daily). Stake = 1% of equity / (4 x
ATR%), at most 10% of equity; half of that when no more than half of IDX stocks are above their 50-day average. No other exit.
Costs: 0.15% / 0.25%, one tick a side, 100-share lots, no buy at an open at the upper limit, no sale while locked at the lower.

**Design 2005-2019, 1x costs.** CAGR 22.9%, Sharpe 1.74, drawdown -20.9%, 64 trades a year, mean +6.7% a trade, win rate
45.1% (break-even 26.7%), PF 2.55. Odd quarters 23.6% / 1.75, even 22.3% / 1.73. 2x costs 17.3% / 1.35 / -29.2%. Holding the
tier 11.6% / 0.60 / -64.8%; IHSG 13.1% / 0.71; v10 5.9-9.3% / 0.58-0.80; random books 95th percentile 6.7%. 2012-2019 is
weaker than 2005-2012 (16% against 30%). 106 versions logged.

**Expected in 2020-2026.** CAGR 8-18%, Sharpe 0.7-1.2. Reason for less: 2012-19 is already half of 2005-12, and round 12's
weekly learned book made 11.9% a year over 2019-26.

**What earlier rounds saw.** They read 2020-26 for other rules. Three choices here lean on their lessons: the breadth
half-size, avoiding tight targets, and momentum as a direction. So the window is unread for this rule, not for the ideas.

**Pass, all of:** (1) CAGR at least 5 points above holding the 1bn+ tier and above IHSG; (2) Sharpe at least 0.87 (half of
design); (3) drawdown within 25%; (4) at least 100 trades, PF at least 1.3, CAGR above 0 at 2x costs; (5) CAGR above the 95th
percentile of 100 random books; (6) CAGR and Sharpe above v10 (both tiers) on the same dates; (7) CAGR above 0 in 2020-22 and
in 2023-26. Report only: the exchange's own panel with delisted stocks (from 2022-12), without the best 10 days, years.
