# Review of lab us_leverage (round 19, 2026-12-22)

**Engine A: HOLDS. Engine B: HOLDS, as a moonshot.** I rebuilt both from the written rule and a fresh Yahoo download before opening
the lab's code. The numbers are real. What is not proven is that the skill part (return beyond owning the same assets) is more than luck.

| | Return a year | Sharpe | Max drawdown |
|---|---|---|---|
| A, lab | 27.2% | 0.83 | 42.3% |
| A, my engine with the lab's January picks (daily correlation 0.998) | 26.6% | 0.82 | 41.7% |
| A, my engine making its own picks (3 mixes x 5 sizes) | 31.2% | 0.88 | 42.7% |
| A, fixed at size 3 all the way, share by share | 29.0% | 0.89 | 39.3% |
| B, lab, from 2018 | 39.6% | 1.07 | 40.3% |
| B, my rolling rebuild (daily correlation 0.988) | 40.2% | 1.12 | 42.2% |

## Why the two versions differ
- The lab charges a heavier yearly drag on funds built before launch (1.9% to 6%); I charged fees plus financing. Mine is lighter, but
  the lab's 2009-26 is 32.5% and mine 31.8%, so little hangs on it.
- The January pick sits on a knife edge. The size-4 version had a 49.6% drawdown before 2004 in my data, just inside the 50% limit. At a 45% or
  48% limit my engine picks size 3 every year (29.2%). At 50% it picks size 4 (31.2%). At 40% it makes 25.6%, at 30% 16.4%.
- I did not rebuild the machine-learning and trend mixes. The lab's procedure never picked them.

## What I tried in order to break A
| Attack | Result |
|---|---|
| Future data | None. Cutting the data at six dates leaves the lab's weights the same to the last digit |
| Bad bars | None in the ten funds since 2004 |
| Shares drifting, trades only when the target changes | 29.0% against 29.2% |
| Costs 2x / 4x at fixed size 3 | 25.6% / 19.2% |
| Fill halfway between open and close / at the next close | 24.4% / 22.4%, against 29.0% |
| Without the best 10 / 20 days | 23.7% / 20.2% |
| Without SMH / QQQ / both | 28.9% / 28.1% / 23.6% |
| Same weights in 1x funds | 11.7%, Sharpe 0.84, drawdown 15.8% |
| Holding the same five assets with no signals, same machine | 20.6%, Sharpe 0.72, drawdown 58.3% |
| Whole book moved in time, 300 shifts | beaten by 2% on return, 1% on Sharpe |
| Dips moved in time, rotation kept, 100 shifts | beaten by none |
| Return beyond the five assets | 9.2% a year, t 2.1; since 2013 8.6%, t 1.7; 2004-12 4.2%, t 0.6 |

What to keep in mind:
- **About 600 versions were tried.** A t of 2.1 is well short of what that many tries needs. The two families were also chosen with the whole
  history in view, and the January chain does not repair that.
- **Before 2010 the leveraged funds are models.** On real funds, 2010-26, the fixed rule made 31.8% with Sharpe 0.94.
- **2025 was gold.** UGL gave 53 of about 78 points of that year's summed daily contributions. Without 2025: 24% to 26% a year.
- **The open matters.** Up to a quarter of the return is earned between the open and the close of the day after the signal. Paper must use opening-auction orders.
- Chance of a 50% fall within ten years: 23% in my resampling of the fixed size-3 rule, 37% in the lab's of the rolling one. Use the lab's.

## What I tried on B
| Attack | Result |
|---|---|
| 2x costs | 37.4% |
| Bitcoin costs 0.25% a side (fixed 0.35 share, size 3) | 40.5% against 41.6% |
| Real IBIT closes from 2024 | 40.7% |
| Without 2020 | 31.6% |
| Bitcoin always held, no trend signal | 33.2%, Sharpe 0.90, drawdown 46.5% |
| No bitcoin, same years, own picks | 37.8%, Sharpe 0.91, drawdown 42.7% |
| Whole book moved in time, 200 shifts | beaten by 1.5% on return, 1% on Sharpe |
| Return beyond the six assets | 14.2% a year, t 2.2 |

Bitcoin mostly smooths the ride: Sharpe goes from 0.91 to 1.12, return from 37.8% to 40.2%. It is Engine A plus one asset picked with hindsight, over
nine years. Do not count A and B as two separate edges.

## Verdict
Paper trade A. Expect 20% to 30% a year at best, with falls of 40% to 50%, and judge it against the no-signal hold of the same five assets.
Run B as the small moonshot. Nothing needed correcting, so there is no corrected return file; my own series are in `data/`.

Not checked: taxes, real auction fills, the lab's 597 trial lines one by one, the ML and trend mixes.
Run order: `dl.py`, `mine.py`, `run1.py`, `run2.py`, `run3.py`, `runb.py`, `run4.py`, `run5.py`, `leak.py`.
