# Review of night_overlays: Overlooked Results on idle US margin, a third

**Verdict: WEAKER. The returns rebuild, but the gain for the whole account does not hold up: +0.3 to +0.6 points a year (steady, aggressive) and -0.2 to +0.1 (moonshot), not +0.7 / +0.9 / +0.6. If the broker asks 100% margin for companies of $250m or less it is -0.4 to 0.0. IBKR's FAQ says it does, according to two web searches. Do not put it on until the broker's own margin table says otherwise.**

| US account, 4 Jan 2016 to 21 Dec 2026 | Lab | My rebuild |
|---|---|---|
| With the overlay | 41.8%, Sharpe 2.98, fall 9.5% | 41.6%, 2.98, 10.9% |
| Without | 36.9%, 2.79, 8.6% | 36.7%, 2.78, 8.6% |
| With, 2x costs | 33.9% | 33.3%, 2.46, 11.6% |
| Overlay alone, after interest | 3.6%, 1.35, 3.8% | 3.6%, 1.41, 3.4% (2x costs 2.8%) |

My simulator was written and run before the lab's code was opened: one account in dollars, positions never rescaled for free. It starts from round 22's reviewed event table, ranking, desk and day-half files, which I did not rebuild. Daily correlation with the lab: 0.90 (overlay), 0.99 (account).

## What it adds, planned points a year at the same bad-case fall
On the corrected accounts of `../review_portfolio`, with its paths. Base and new account share their random draws.

| | Steady | Aggressive | Moonshot | 2x costs |
|---|---|---|---|---|
| Lab | +0.7 | +0.9 | +0.6 | +0.2 / +0.2 / 0.0 |
| Versions chosen at the table's costs (as the lab) | +0.6 | +0.5 | +0.1 | +0.3 / +0.3 / 0.0 |
| Versions chosen at the careful costs | +0.3 | +0.3 | -0.2 | +0.1 / +0.2 / -0.2 |
| Table costs charged | +0.1 | +0.1 | | -0.6 / -0.5 |
| My own ranking on 13 price and volume facts | -0.1 | 0.0 | | -0.4 / -0.3 |
| 100% margin on the overlay's companies only | 0.0 to +0.4 | 0.0 to +0.4 | -0.4 to 0.0 | 0.0 to +0.2, moonshot -0.3 to -0.1 |
| 100% margin on the desk's small companies too | -0.4 to -0.1 | -0.4 to -0.1 | 0.0 | -0.2 to 0.0 |

## Why the lab's gain is larger
1. **Random draws.** The lab compares accounts drawn with different random numbers. Its own simulator with the same draws gives +0.6 / +0.6 and 0.0 / 0.0 at 2x costs.
2. **March 2020.** With the lab's choice of versions the overlay lost 0.9% from 20 February to 18 March 2020, with a choice at the costs it really charges 2.4%. That alone moves the gain by 0.2 to 0.3.
3. **The base.** The lab used the portfolio lab's accounts from before their review. On those my paths give +0.2 / +0.3 / -0.3, so this explains nothing.

## The broker decides
- Two web searches summarise IBKR's FAQ (content 69636484) as: a security worth $250m or less has a 100% margin requirement. IBKR refused my direct request for the page, so I did not read it myself.
- 86% of the overlay's purchases are that small. The lab's own drop rule (over 75% on ten picks) would end it on day one.
- The US Desk also holds small companies on 50% margin in the plan. At 100% the day half shrinks to 88% of its size and the steady plan loses 0.2 points, moonshot 0.7. That is a question for the portfolio, not only for this lab.

## A wrong label
The rule names the Nasdaq day half, but the lab's US figures and return file leave it out. With it inside, the US account makes 45.9% without and 51.1% with the overlay (Sharpe 3.08 and 3.26, fall 7.8 and 9.0%, 40.4% at 2x costs).

## What held
- Weekly link with IWM, SPY, desk and Engine A about nil; 2.5% a year left over (t 3.0). It is not market exposure.
- 20 shuffled rankings: 1.2% a year on average, best 2.4%, against 3.6%.
- One session later 2.9%, all 72 versions 3.2%. No future data found in the lab's margin, cash or loan steps.
- 1,469 releases bought on 806 days: 57% won, +4.8% on average, +3.5% over IWM, middle +0.8%. The lab counts 1,613 on 868 days and a middle of -0.3%; I did not trace that gap, other versions are part of it.
- Without its best 30 releases the overlay makes 1.7% a year. Dead companies doubled: 2.5 to 3.4%.

## Not checked
The broker's real margin on current picks, real auction fills, the crash table built from 2008, and the raw 8-K table (round 22's review rebuilt it).

## Files
`mine.py`, `acct.py` (simulator), `r1.py` to `r9.py` in order, outputs in `data/r*.txt`.
`returns_us_account_with_overlooked_rebuilt.csv` (same form as the claim), `returns_overlooked_third_rebuilt.csv` (overlay alone), `returns_us_account_with_overlooked_and_day_half_rebuilt.csv`.
