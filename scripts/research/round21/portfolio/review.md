# Review of the round 21 portfolio lab (2026-12-24)

I rebuilt the three accounts from the return files with my own code (`../review_portfolio/`). I read the lab's code first, so this checks the arithmetic; it is not a blind rebuild.
My code takes nothing from the lab except, for the menu test, its list of book files and which books it left out.

## Verdict
**The accounts rebuild exactly and the plan is fair: about 14%, 18.5% and 21% a year. One error flatters the tested numbers: more than half of what the do-not-hold list seemed to add is a change of simulator, not the list.**
The hedge on Filing Drift is what makes the bad-case fall smaller. The extra return over round 20 is not proven.

| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Lab, tested 2022 to Nov 2026: a year / worst fall | 48.9% / 7.9% | 67.7% / 9.7% | 81.3% / 9.5% |
| Rebuilt from the same files | 48.9% / 7.9% | 67.7% / 9.7% | 81.3% / 9.5% |
| **Corrected list books** | **48.0% / 7.9%** | **65.1% / 9.7%** | **78.2% / 9.5%** |
| Corrected, at 2x costs | 37.7% | 51.7% | 61.0% |
| Corrected, books picked each January (two a place, by Sharpe) | 32.8% / 6.3% | 38.3% / 6.6% | 44.5% / 8.2% |
| Corrected, picked each January, average of four ways | 32.5% | 38.1% | 42.8% |
| Lab plan: a year / bad-case fall / chance of losing half | 14.2% / 28% / 0.1% | 19.2% / 38% / 0.8% | 21.9% / 43% / 1.8% |
| **Corrected plan: a year (5% to 95%)** | **13.8% (-2 to 31)** | **18.5% (-4 to 45)** | **21.0% (-5 to 53)** |
| **Corrected: worst fall in 3 years, middle / bad case (1 in 20)** | **11% / 28%** | **15% / 38%** | **17% / 44%** |
| **Corrected: chance of falling by half in 3 years** | **0.1% or less** | **0.8%** | **2.1%** |
| Corrected: chance of being down after 3 years | 7% | 9% | 10% |

"Falling by half" is measured from the highest point reached. Other random seeds give 0.0 to 0.1%, 0.7 to 0.8% and 1.8 to 1.9%.

## The error: list books at another simulator's level
Each list book is the paper book until 2023, then the vetoes lab's own series. That series comes from another simulator, which makes more even **without** the list. The review of that lab said to use the gain, not the level.

| 2024 to Nov 2026, a year | Book on paper | Vetoes lab, no list | Vetoes lab, with list | Corrected: paper book + daily gain of the list |
|---|---|---|---|---|
| Flow Book v2 | 47.4% | 51.2% | 53.4% | 49.5% |
| Big Money Lean | 45.5% | 48.5% | 52.9% | 49.7% |

- Flow Book in 2024 shows it best: 40% on paper, 56% in the other simulator without the list, 59% with it.
- In the aggressive account the list adds 2.0 points a year (61.6 to 63.6%), not 4.8 (61.6 to 66.4%).
- Tested gain over round 20's aggressive account: +2.2 points a year (5% to 95%: -0.3 to +4.6). The lab says +3.7 (+0.5 to +6.9). **The corrected range includes zero.**
- Planned growth moves less, because the luck cut had removed most of it: Flow Book 16.7% (lab 17.6%), Lean 12.9% (13.5%).

## Against round 20's accounts, same simulator
| Planned a year / bad-case fall / chance of half | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Round 20 | 13.1% / 32% / 0.1% | 17.8% / 44% / 2.1% | 20.8% / 55% / 8.9% |
| Round 21, corrected | 13.8% / 28% / 0.1% or less | 18.5% / 38% / 0.8% | 21.0% / 44% / 2.1% |
| Round 21, if the hedge does nothing | 13.4% / 35% / 0.4% | 18.2% / 45% / 2.5% | 20.5% / 53% / 7.1% |

So growth is about the same, and the fall is smaller only while the hedge works. The hedge does not raise the tested return: without it aggressive makes 67.0% instead of 65.1%, with a fall of 10.5% instead of 9.7%.

## Harder cases (corrected books: planned a year / bad-case fall / chance of losing half)
| | Steady | Aggressive | Moonshot |
|---|---|---|---|
| Half the planned edge | 6.9% / 33% / 0.1% | 8.2% / 44% / 2.3% | 8.7% / 50% / 5.0% |
| Crypto crash day every 5 years, not 10 | 12.0% / 32% / 0.2% | 15.2% / 45% / 2.6% | 17.0% / 51% / 5.4% |
| Every crypto crash also starts a March 2020 in stocks | 13.2% / 31% / 0.1% | 18.0% / 42% / 1.7% | 20.4% / 47% / 3.7% |
| Every March 2020 the paths draw also crashes crypto, on top of the lab's crashes | 12.7% / 31% / 0.1% | 15.8% / 45% / 2.1% | 18.0% / 50% / 5.1% |
| Crypto crash loses 1.5 times as much | 13.3% / 32% / 0.1% | 17.3% / 49% / 3.9% | 19.7% / 55% / 10.4% |
| Flow Book earns nothing | 10.0% / 30% / 0.1% | 10.2% / 42% / 1.4% | 11.6% / 47% / 3.4% |
| Each book's plan without its best year since 2022 | 9.2% / 31% / 0.1% | 11.0% / 42% / 1.5% | 12.4% / 47% / 3.5% |

## What I tried to break
| Attack | Result |
|---|---|
| Weights that saw the future | None. Random numbers in place of all later data leave every January's weights the same, 2022 to 2026 |
| Books chosen with hindsight | Still the largest weakness, and the lab says so. 100 random menus have a median of 21%, 31% and 34% a year; 95% of them make less than 31%, 44% and 56% |
| January picking, old pool against new pool, four ways | Return is higher with the new books in three of four ways in each account. **The worst fall is larger in three of four as well** (aggressive by return, three a place: 9% to 16%). The report leaves the falls out |
| Returns not shrunk for luck | All six are cut by the written rule, and my own code gives the same plans. Lean is the weak one: without 2026 it plans 1.9%, not 12.9% |
| Leverage costs | None missing in the tested accounts. Crypto books pay funding inside their returns, and the moonshot pays 5.5% on the borrowed US part. Monthly paid resets instead of free daily ones: 48.3%, 65.0%, 77.5% |
| Correlations in a crash | Weekly correlation between places is -0.05 to 0.21 since 2022, and 0.41 between the two IDX books. In February and March 2020 the stock books fell together: Vote -16%, Neural Three -26%, Engine A -26%, Filing Drift -5% hedged, -28% unhedged |
| Dates across markets | IDX a day earlier and US a day later, the reverse, and crypto a day either way: at most 0.3 points of return and 1.1 of worst fall |
| Books counted twice | None. The new Filing Drift and the list books replace their old versions. Vote Book and Neural Three share neural nets; that overlap is inside the simulated returns |
| One year or one book | Without 2025: 33.7%, 48.5%, 59.7%. Without Flow Book: 46.4%, 56.1%, 67.0%. Without Filing Drift the worst fall is 13%, 19% and 22% |

**A smaller fault, no effect on the accounts.** The Malaysia, Hong Kong and Singapore books were never turned into dollars: the currency file holds none of the three, and the code skips them silently (`mix21.py`, line 59). Their rows in the first table are in local money. All three are out anyway.

## What I would change
1. Quote 48%, 65% and 78% as tested, and 14%, 18.5% and 21% as the plan. Say that the list adds about 2 points tested, not 5.
2. Sell the Filing Drift change as a smaller fall, not as more return. Check first that IWM can be borrowed.
3. Moonshot: prefer crypto at 1.75x with the US part at 1.5x. It plans 18.8% with a 38% bad case and a 0.8% chance of half, about the same as aggressive. At 2.25x it plans 2 points more with 2.1%.
4. "Total leverage 1.0x" leaves out the IWM short, which comes on top of a US account that is already fully used.

## Not checked
- **The books themselves.** I took each return file as given. The hindsight factors, one crash day in ten years, the 27% and 28% crash losses and the 1.5% yearly exchange failure are the lab's or earlier reviewers' judgement.
- **Whether the US part fits its margin rules** when Filing Drift is fully invested, above all in the moonshot. I did not count how often that happens.
- Real opening-auction prices, the cost of borrowing IWM, taxes, market impact, and moving rupiah abroad.
- **Crypto books in a March 2020.** Flow Book's file starts in 2022 and Lean's in November 2023. Their earlier days are borrowed from 2024 to 2026.
- The coin lists' own flags. I used the vetoes lab's daily series with and without the list.
- The rupiah figures, December 1 to 21, the smallest account sizes, the volatility-target test, the leverage table except the moonshot rows above, the "Added" column for each book, and the Shared Coin Account's crash figure.

## Files
`../review_portfolio/`: `panel.py` (returns, weights, simulator), `r1.py` (rebuild, future data, dates), `r2.py` (level of the list books), `r3.py` (corrected accounts, costs, resets, one book out, crash weeks), `r4.py` (January picks, random menus), `r5.py` (forward paths), `r6.py` (against round 20), their output in `out_r1.txt` to `out_r6.txt`, and `returns_<account>_corrected.csv`.
