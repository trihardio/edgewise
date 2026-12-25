# Review of lab all_versions, round 23 (25 December 2026)

| Claim | Lab: % a year / Sharpe / worst fall | My rebuild, same costs | With memecoins at the brief's 1% a side | Verdict |
|---|---|---|---|---|
| Flow Machine, best two layers | 35.7 / 2.02 / 12.2 | 35.7 / 2.03 / 12.0 | **31.0 / 1.80 / 12.5** (one layer: 27.6 / 1.66 / 15.3) | WEAKER in level, the switch holds |
| Small Coin Carry, best five | 17.7 / 6.11 / 5.2 | 17.8 / 4.80 after T-bills / 5.2 | 16.4 / 4.37 / 5.7 (one version: 14.9 / 3.61 / 5.6) | HOLDS |
| Miner All, three bands | 24.1 / 1.51 / 14.0 | 24.2 / 1.52 / 14.0 | **20.1 / 1.29 / 14.1** (one setting: 17.7 / 1.17 / 13.7) | WEAKER in level, gain not proven |

My simulators (`fm.py`, `cx.py`, `mx.py`) were written before I opened the lab's code. Old and new form run in one account each, weights drift,
every resize is charged. The code agrees with the lab's daily returns at a correlation of 0.9999, 0.997 and 0.9998.
Rebuilt: the Flow Machine target list from round 19's table of facts (identical), the layers, the carry signals and all 72 versions. Not rebuilt: that table, the
miner's formula bags (the round 20 review's corrected files) and the raw bars, which reviewers of rounds 19 and 20 built.

## The fault in level
Flow Machine and Miner All charge memecoins 0.15% a side. The brief asks for 1% slippage plus the fee. The lab says so in its weakness line, but
the headline numbers leave it out. It takes 4.7 and 4.1 points a year. At 2x of these costs: 20.0 and 7.3% a year. The corrected daily returns are in this folder, with the old form at the same costs.

## Flow Machine: is the gain real?
- Gain over the live pick +2.9 a year, weekly t 2.4, bootstrap +0.5 to +5.4. With memecoin costs +2.7, t 2.3. A day late 33.3 against 29.8. 2026: -1.6.
- **Against the mean of the two layers held alone the gain is 0.0.** All of it is the pick choosing the wrong one of two near-equal layers.
  Their past Sharpes differ by 0.02 to 0.06 each January.
- Ranking on the 1st of any other month: the gain is 1.3 to 3.1, mean 2.1. On six other base books it is 1.7 to 4.0. So the pick is worse than the mean on every
  start day, but the same few years decide all of these runs. Expect 0 to 2 points and a fall about 2 points smaller.
- My ranking on data to 30 November puts trend+vt first for 2027; the live file, on data to 21 December, puts trend first. That is a coin toss.
- **Easier to build:** one 0.2% band on the whole account, without a shadow holding for each layer, made 36.4 / 2.06 / 11.9 (old costs).

## Small Coin Carry
- Gain +1.6 a year (t 2.8, bootstrap +0.8 to +2.5), without 2021 +1.9. At 2x costs +1.2 (t 0.9). A day late +1.6 (t 2.7).
- Ranked on the 1st of each of the 12 months: gain 0.6 to 1.6, mean 1.2. January is among the best start days.
- If a pair whose leg stops trading is closed at the last close instead of the price before, the gain is +0.8 (t 1.2).
- Memecoin perps at 1%: gain +1.3 (t 2.9). **Plan with about one point a year.**
- No coin gives more than 0.19 points a year of the gain. The largest day (8 February 2026, RVV, +1.7) is a price spike on Gate that mostly reversed the next day.
- Sharpe 6.11 does not take off T-bills. After T-bills it is 4.8 (live pick 4.0).
- Random fixed sets of five made 15.1 to 17.1%, middle 15.7; the lab's note on this holds. The ranking beat the middle version in every year, by little in 2025 and 2026.
- Gaps to the lab: my account starts empty on 1 January 2021 (it differs for a few weeks) and pays to close on the last day. From 2022 to 19 December 2026 the two are equal.

## Miner All
- Gain +1.9 a year, t 1.4, bootstrap -1.0 to +5.2. 2024 gives +10.4 of it; the other four years sum to -0.9. The pick held 15-day smoothing in 2024.
- By single bag of formulas the gain is -1.7 to +2.9: five bags up, three down.
- All 14 settings at once give the same (24.2 / 1.52 / 13.6). One fixed setting, 5 days and 0.2%, made 24.9 / 1.54 / 13.8 with no extra bookkeeping.
- If the live pick is also allowed to choose at 2x costs, it makes 13.8 against 15.0, not 12.6.

## Not checked
What each change adds to the six-book portfolio (I read the lab's log, I did not rebuild it). December 2026 for Flow Machine. Real slippage on small coins.
The memecoin list is round 16's and is of today, so coins are classed with hindsight.
