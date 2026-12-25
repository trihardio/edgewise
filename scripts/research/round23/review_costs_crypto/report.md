# Review of lab costs_crypto (25 December 2026)

Own simulator and gap rule, written from the claim text before the lab's code was opened. Lean targets, prices and funding: the round 22 reviewer's panel (raw files; the lab uses the same lean targets).
Flow v2 targets: the round 19 reviewer's code, not the lab's source. Old and new forms always run in one simulator. Gains are points a year at the old form's swings.

| | Lab: % a year / Sharpe / fall | Mine | Verdict |
|---|---|---|---|
| Cost Gap on Big Money Lean, chain | 41.4 / 1.77 / 17.0, old 38.9 / 1.56 / 18.7 | 41.4 / 1.76 / 17.0 with its sizes, 37.5 / 1.66 / 16.9 with sizes I chose blind from two other books; old 38.8 / 1.56 / 18.7 | WEAKER |
| Flow and Lean in one account, chain | 54.8 / 3.80 / 4.9, old 56.9 / 3.35 / 6.3 | 54.6 / 3.78 / 5.1, old 56.8 / 3.35 / 6.2, daily correlation 0.995 | HOLDS |

## Claim 1: the arithmetic is right, the win is mostly a cost nobody charges
- **The gain by what a memecoin costs a side** (fixed size 0.05, 1x):

| Memecoin cost | Big Money Lean | Seven books together |
|---|---|---|
| 1% (the claim) | +4.3 (t 2.8) | +2.9 (t 4.2) |
| 0.28% (nine of ten memecoins in round 22's order books) | +1.3 (t 0.9) | +1.1 (t 1.9) |
| 0.15% (what `flow_book.side_cost` charges the live lean and Flow accounts) | +0.8 (t 0.7) | +0.8 (t 1.5) |

- At 0.15% the gap saves 2.3 points of cost a year and gives up 1.8 points of return before costs. The chain then earns less than the old form: 43.3 against 46.7% a year, Sharpe equal.
- At double costs it holds: seven books +6.9 (t 7.9) with 1% memecoins, +3.2 (t 4.4) at 0.28%, +2.6 (t 3.7) at 0.15%. It is insurance against costs being worse than we think.
- **"Big Money Lean as it runs" is not what runs.** The lab used the average of all 243 versions. The live book averages the 20 best, picked each half year. With those: old 40.8 / 1.49 / 24.2, chain 44.1 / 1.73 / 21.6,
  gain +6.1 (t 1.6), fixed 0.05 +5.2 (t 3.6); at 0.15% memecoins +1.0 (t 0.8). The conclusion does not change.
- **Do not replace the bands of Flow v2 and Miner All.** Against their present 0.2% band the gap gives 0.0 and -0.1 at 0.15% memecoins, 0.2 and 0.0 at 0.28%. Flow v2 at 00:00 fills, 2024-26: -1.1 (t -0.9).
- Fresh dates, Flow v2 October 2020 to December 2021: fixed 0.05 -0.7 to -1.2 a year against the band, -2.5 to -3.1 against trading to target; size 0.10 loses 5 to 8. The lab said so itself.
- Round 22's band of 0.1% x cost / 0.15% is as good on Big Money Lean (gap +0.4 over it, t 0.3) and on both leans (-0.3).
- The keep rule tests nothing: the gap pays 53 to 61% of the old costs in every test, so "at most 80% of the shadow's costs" passes whether it earns or not. Judge the return only.

## Claim 2: holds, and the gain has the same limit
- By year 2024 +17.8, 2025 +61.1, 2026 to November +51.6. December 2026 to the 22nd, which the lab did not have: +0.2 (old form -0.2).
- Gain over the old form: chain +5.9 (t 1.8), fixed 0.05 +4.6 (t 3.7). At 0.28% memecoins +1.8 (t 1.6), at 0.15% +1.3 (t 1.2). At double costs with 1% memecoins 51.3 / 3.60 / 5.1.
- In plain return the chain earned less than trading to target (54.6 against 56.8); it is steadier, not richer. Fixed 0.05 earned 61.5.
- Netting removes 13% of the positions and is worth nothing without the gap. With it, one account beats two gapped accounts by 1.7 points.
- No market exposure (beta to bitcoin 0.04, to the average coin -0.02), gross 0.84, at most 1.42. Targets a day late: 56.9. Trading at 08:00 or 12:00 UTC: 60.7 and 57.9. No future data found.
- **A few coins:** without the best 3, 10 and 20 coins 41.3, 24.4 and 11.9% a year. LAB, PIPPIN and BEAT lead.
- Six-book aggressive plan with my series: today 18.9, gap 19.4, one account 19.8 (lab 19.1, 19.7, 20.0); double costs 7.4, 10.7, 11.7. With 0.15% memecoins 20.4, 20.1, 20.2: nothing at 1x; 11.8, 12.8, 13.4 at double costs.

## Before wiring
- `cost_gap.py orders()` returns an empty weight for a coin with a target and no entry in `side`. Give it a cost for every target coin.
- Use fixed 0.05. Put it on the books without a band; leave Flow v2 and Miner All alone.

## Not checked
How the lab built the weights of Flow Machine, ML Book, Winner Picker, Miner All and Gate Crowd (I ran its weights in my account). The steady and moonshot plans. Fills inside the order book for real money.

The lab's own table (`costs_crypto/data/g1.csv`) agrees at 0.15% memecoins: Big Money Lean chain -0.2 (t -0.1), 46.7 to 43.7% a year. The claim's "+0.8 (t 0.8)" is the average of the seven books, not this book.
Scripts: `lib23.py` (account and rule), `r1.py` to `r8.py`, `f0.py`; logs in `data/`.
