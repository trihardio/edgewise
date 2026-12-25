# Round 23, lab one_account (25 December 2026)

## Verdict
**One rule around the six books earns its place: keep on the exchanges only the money the coin positions need, and the rest of the coin money in Treasury bills. It adds 1.1 points of plan to the steady account and 0.5 to the aggressive one, and the bad-case fall gets smaller. Every other rule I tried is noise, costs money, or trades return for safety at the going price.**

| Three years ahead, five fresh seeds | Steady now | Steady, half of the coin money outside | Aggressive now | Aggressive, a fifth outside |
|---|---|---|---|---|
| Planned a year (middle) | 13.2% | **14.3%** | 18.1% | **18.6%** |
| Bad-case fall (1 in 20) | 25.0% | **22.7%** | 34.3% | **34.0%** |
| Planned with half the edge | 6.7% | 7.7% | 8.3% | 8.7% |
| Planned at double costs | 7.2% | 8.3% | 10.1% | 10.6% |
| Tested 2022 to Nov 2026 (hindsight in the menu) | 44.1% | 44.9% | 60.8% | 61.2% |
| Tested at double costs | 35.5% | 36.3% | 49.0% | 49.4% |

My simulator plans 0.2 to 0.5 points above the round 22 review (13.0 and 17.6%). Read the differences, not the levels.

## The rule
Coin positions, weights and evening-out stay as in round 22 (`../../round22/portfolio/accounts.json`). Steady (coins 1x): half of the coin money stays outside the exchanges. Aggressive (coins 2x): a fifth. That part sits in Treasury bills at the US broker.
Top the exchanges up once a month, and at once when the money there falls below 75% of what it was at the last top-up. The two accounts then strain the exchanges alike: 2.5 and 3.1 dollars of positions for each dollar there.

- **Where the gain comes from:** bills pay about 4%, and coin margin pays nothing. An exchange that fails takes less. For the aggressive account 0.3 points are interest and 0.2 are failures avoided.
- **Range:** steady +0.6 (tested, interest only) to +1.5 a year (an exchange fails 4% a year). Aggressive +0.3 to +0.7. The choice of seed moves it by less than 0.1. It needs no forecast, so there is no luck to test for. Bills at 2% instead of 4% would cut the gain by about 0.35 (steady) and 0.15.
- **By year, tested, steady (aggressive):** 2022 +0.3 (+0.1), 2023 +0.9 (+0.4), 2024 +0.9 (+0.5), 2025 +1.2 (+0.7), 2026 +0.9 (+0.6) points.
- **What a crash leaves:** at the worst prices of 10 October 2025 the exchange money keeps 47% (steady) and 34% (aggressive, 48% today). The worst month since 2022 left 81% at 2x with a fifth outside. More than 30% outside at 2x is too much: the paths look better only because they stop the loss at the money on the exchange.
- **Freed money into the other four books instead of bills:** +1.3 points of plan, but the bad case rises by 1.3 too. On real days +3.1 a year, and +0.1 (-0.2 to +0.5) at equal swings. That is more risk, not a gain.

**Interest on the margin itself** would add 0.6 more (today's account with interest: 18.9% against 18.3% on the same seeds). OKX shows 3.50% a year on USDG, counted at 98% as futures margin ([page](https://okx.com/ul/F09h3d)). I assume 1.4% a year over all coin money, because half is on another exchange and losses are settled in USDT.
It is **not in the claim**: OKX's own pages do not say that margin in use keeps earning, or that Indonesia may take part. Binance's BFUSD can hold back redemptions for up to seven days ([page](https://www.binance.com/en-KZ/support/faq/98e52d2bf2db4e0c963fb41004080826)); its rate is not public without an account.

## What does not help
"At the same bad case" means read off at today's fall by changing the coin size. Real days are 2022 to November 2026, weights set each January from earlier days.

| Rule | Paths, points a year | Real days, points a year at equal swings (5% to 95%) | Answer |
|---|---|---|---|
| Even out every day | -1.6 growth | -0.3 (-1.1 to +0.6); return -3.4 | Never. Costs 1.1% of the account a year |
| Every week | -0.6 growth | +0.5 (-0.4 to +1.3); return -2.2 | No |
| Inside a place monthly, between places yearly (now) | 0 | 0 | **Keep** |
| Only once a year | +0.4 growth | -2.0 (-3.2 to -0.8) | No |
| Band of 20% / 30% / 50%, looked at weekly | +0.3 / +0.3 / +0.4 growth | +0.9 / -0.4 / -0.2 | Noise |
| Pick the evening-out or sizing rule each January | | +0.2 to +0.4 (-0.8 to +1.4) | Noise |
| Equal money in each book | -2.1 growth | -6.2 (-9.2 to -3.3) | No |
| Growth weights, full / half | -1.3 / -0.4 growth | | No. 48% bad case if the edge is half |
| Tilt to the past Sharpe | | +1.7 (-0.6 to +4.1) | Not proven |
| Size by the account's swings, 20 / 60 days | -0.4 / +0.7 growth | +0.6 / +0.3, both across zero | Noise |
| More coins after a fall (1.3x) | -0.6 growth | never fired | No |
| Drop a book after a losing 12 months | -0.3 growth | | No: within three years it throws out 72% of the good ones |

**Half size after a fall of 15%, back at 8%, is insurance and no gain.** The paths like it: bad case 34 to 29% for one point of return a year, where a constantly smaller size would cost about 2 points. 34 of its 36 neighbours beat a constant smaller size.
Two things speak against it. With half the edge the advantage is gone (-0.1). And on 55 real books it timed slightly badly (-0.026 per yearly swing, t -1.4) and ended with the same fall as a constant smaller size (30.7 against 31.3%). It never fired in the tested accounts. I do not claim it.

**Share of crypto (aggressive, 2x).** 30% of the money plans 17.5% with a 33% bad case, 35% gives 18.0 and 35%, 40% gives 18.4 and 38%. Five points of share buy about half a point of return for two and a half points of fall. There is no best share; 35% is fine, and above it the price gets worse.

**Rupiah.** Neural Three is 95% invested, so interest there is worth 0.4 points of the book: nothing. The Vote Book is 40 to 71% invested. Interest is worth 2.0 to 2.7 points of that book and is already in the plan at 80% of the bank rate, but the paper account does not credit it.
Rupiah money-market funds paid 4.5% on average over the year to May 2026 ([Bareksa](https://www.bareksa.com/berita/reksa-dana/2026-05-26/reksadana-pasar-uang-satu-satunya-kelas-aset-berkinerja-positif-sejak-awal-2026)), about what the test assumes.

## When a book is worth less than planned (aggressive, one seed: 17.9% / bad case 36%)
| Book | Half its edge | None of it (coins 0, others 4%) |
|---|---|---|
| **Flow Book** | 14.0% / 37% | **10.5% / 38%** |
| Both leans in one | 15.4% / 37% | 13.1% / 37% |
| Filing Drift, fresh | 16.6% / 37% | 15.2% / 38% |
| Vote Book | 17.0% / 36% | 16.1% / 37% |
| Neural Three | 17.1% / 36% | 16.4% / 37% |
| Engine A | 17.3% / 36% | 16.8% / 37% |
| All six at half | 8.0% / 41% | |

**When to give up on a book:** when its result since the start is 2.3 standard errors under its plan, looked at every quarter after the first year, with its money going to the others. That throws out 7% of the good books and 28% of the dead ones in three years. It costs nothing if all six are alive and adds 0.6 points if a quarter are dead. Any faster rule mostly fires good books.

## The 68 paper accounts as a menu
66 have a daily series (not Weekend Snapback and its late entry) and 64 have 40 weeks since 2022. Those 64 behave like **about 19 separate bets**. `menu.csv` has all of them with plan, swing and closest twin; `missed.csv` what each cluster was worth.

- **Could go without loss, a twin is as good or better (weekly correlation):** Flow Book v2 without the list (1.0), Flow Machine (0.89), Big Money Lean without the list (1.0), one of the two Winner Pickers (0.93), IDX Vote Book, old timing (0.97), Nine IDX Books without the list (0.97), Leveraged Engine B (0.88), Winter Shield or Snapback Shield (0.97),
  Coin Rotation without trend (0.91), Taiwan second board (0.86), Filing Drift first form and first auction (0.83), Crash Net and New-venue Fade in their old January-pick form.
- **Planned under Treasury bills:** ML Book, Unlock Jump, Lock-up Fade, Event Book, Quarter Opener, As-One Seller, Insider Scorecard, Cascade Rebound, Upgrade Fade, Calm in Bulls, Rescue Book.
- **All ten IDX stock books are one bet.** Adding another IDX breakout book adds nothing.
- **Would be missed:** Flow Book first, then Lean and Filing Drift (table above). From the past alone: Small-Coin Carry, the Filing Drift family, Winner Picker, one IDX book and Volatility Options. Small-Coin Carry shines because it hardly moves (2.8% a year); its plan is 5%, so it is a cash substitute.
- **Pruning test with rolling choices:** each January keep only the book with the best past Sharpe among twins above 0.5, by earlier years only. That leaves 20 to 30 of 47 to 63 books. At equal swings the whole menu then makes +2.6 points a year more (0.0 to 5.1); above 0.7 +0.4 (-1.1 to 2.0). So half of the accounts can go without loss.
- **Do not read much into the first year.** If no book had an edge, 10 of 64 would still show a Sharpe above 1 after a year, and the best 2.1. If every plan is right, 42% of the books are under bills after a year, and the six together with a chance of 13%.
- An old form beside a new one still answers "is the change real?", so stop those only when that question is settled. Paper accounts cost attention, not money.

## Sameness, tier, live source
- **Same bet as the round 22 accounts** by design (correlation with today's account above 0.99). `same.py` finds no single book above 0.7: the closest are Green Days balanced (0.69 a week, steady) and Green Days richest (0.68, aggressive). It is a change to where money lies.
- **Tier: WIN** for its size. Positive in all five years, at double costs and without 2025, in every hard case, and arithmetic instead of a forecast. It is half a point to a point, not a new edge.
- **Live source:** FRED DTB3 (three-month bill rate, free, already read by the Engine A account), and the coin ledgers for the money on each exchange.
- **Keeps it (30 June 2027):** interest credited is at least 80% of the bill rate on the outside money, and at most one emergency top-up in six months.
- **Ends it (any day until 30 June 2027):** a coin position has to be cut because the money on the exchange ran short, on a day when the full coin money would have carried it; or bills pay under 1%.

## What could break it
- **A crash on a weekend.** The broker cannot send dollars before Monday or Tuesday. The money on the exchange has to survive alone, and it has a third less room in the aggressive account.
- Deeper crashes than 10 October 2025: at 1.5 times that loss the aggressive bad case is 43% with or without the rule.
- 1.5% a year for a failing exchange is a judgement. At zero the gain is interest only (about +0.7 and +0.3).
- Money outside is taken as a constant share; real top-ups are monthly and cost about 0.02% a year. Taxes are not counted.
- The menu and the six edges were chosen with 2022 to 2026 in view. I compare rules on them; I did not test the books again.

## Method
`sim.py` holds each book as its own pot and charges every move (coins 0.10% on positions, IDX 0.25% and US small companies 0.25% of what moves, rupiah transfers 0.5%, others 0.1%). It gives round 22's plan back (17.65% and 35.4% against 17.7% and 35%). Rules were tried on seeds 1 to 3, 21 and 22; the results above come from 11 to 15, 31 to 35 and 41 to 45, except the paths column of "What does not help", which is from the first seeds.
The share-of-crypto figures use seeds 1 and 2, the table of dead books seed 1. **Tries:** 436 account versions in `trials.csv`, plus 4 ways to prune the menu.
Run order: `e0.py`, `r1.py` to `r17.py`, `c1.py` to `c3.py`, `trials.py`, all through `scripts/heavy.py`.
