# picks_coins: the coin picks he sees

**In one line:** the screener's own coin rows lose money, chart patterns add nothing to a coin ranking, and a ranking by money flow, funding and open interest earns when it is traded
as pairs (best coins long, worst coins short). Honest rolling figure: **35.4% a year at 1x, Sharpe 1.50, worst fall 22%, 2022 to 20 December 2026**. A single pick is right 50 to 57 times in 100.

## 1. The picks as they were given
| What | How many | Result |
|---|---|---|
| Crypto trades the bot took from the screener, 28 Nov to 20 Dec 2026 (18 days) | 65 strategy setups (11 have no record of their strategy) | -0.29R long (35), -0.48R short (30) |
| | 219 level-limit plans | -0.07R long (117), +0.28R short (102, 12 days, falling market) |
| Swing rows as shown, replayed on every day and coin 2022-26, own stop, 2R target, 30 days | 32,870 rows, 1,646 days | target hit 24%, stop 50%, -0.05R, -1.7% a pick. A random coin with the same stop: -0.08R |
| The screener's score | same rows | does not sort them: under 45 points -0.07R, over 65 points -0.03R |
| Journal: 22 crypto picks, all from one evening (23 November) | 18 checked again | the journal says +0.72R; from the price when the scan ran, after costs, +0.31R |

Intraday rows and every-coin limit plans were replayed before (round 15: -0.10R and -0.14R; 5 December note: 780,000 plans, no edge). They were not run again.

## 2. The ranking (`coin_rank.py`)
- Score = half Flow Book v2's score of today, half the weight that book already wants. Slice: the 200 coins that traded most the month before. It uses the live book's own facts, so there is no new feed.
- Trade: fill 04:00 UTC, at most 7 days. Best 10 long, worst 10 short, same money on both sides, less money on coins that move more, a new seventh of the account each day. The do-not-hold list applies to longs.
- Checked on the live caches: 0.95 rank correlation with the research score, 8 or 9 of the 10 best and worst coins the same. The list of 23 December is in `today.csv`.
- Not worth adding: Big Money Lean (no gain), Winner Picker as shorts (went bankrupt), low volatility, a fit of all 20 scores (worse in all 18 versions).
- Coins only Bybit lists get no grade: 7 liquid ones a day are left in 2026.

## 3. The honest chance for each grade (7 days, its printed plan, all costs)
Two measurements: the hand-made Flow score (its facts were chosen with these years in view) and a score whose facts were picked blind each January. `rules.json` shows the lower one.

| Grade (place in the day's ranking) | Long: beats the usual coin | Long: makes money | Long: average | Short: beats | Short: makes money | Short: average |
|---|---|---|---|---|---|---|
| A (best 3%) | 57 / 50% | 47 / 44% | +1.0 / +0.1% | 56 / 55% | 57 / 57% | +1.8 / +1.5% |
| B (next 3%) | 53 / 51% | 45 / 45% | -0.4 / 0.0% | 54 / 52% | 57 / 55% | +1.5 / +0.6% |
| C (next 6%) | 51 / 50% | 43 / 44% | -0.6 / -0.3% | 53 / 51% | 55 / 55% | +0.6 / +0.2% |
| D, F | 49 to 51% | 42 to 44% | -0.2 to -1.2% | 49 to 51% | 54 to 55% | -0.2 to +0.2% |

- When wrong, an A long loses 10.5 to 11% and an A short 12 to 13%. When right they make about 14% and 12%.
- Basket of the best 5 long and 5 short: makes money in 59% (hand-made) or 54% (blind) of weeks; 1 week in 20 loses over 7 to 8%.
- **99% is not there.** The fit made to be right most often reached 60.7% and lost 22 to 100% a year, because it shorts wild coins and one of them jumps.
- Never the long side alone: the ten long picks made -1.3% a year (2022 -76%). Shorts alone lost 54% in 2023.

## 4. Do chart patterns add anything? No.
48 patterns, chart checks and strategy signals, over 3 and 7 days, against same-day coins of the same rank: 0 of 96 pass the luck bar (|t| 3.4). Buying RSI under 30 did 1.0 point a week worse than its peers.

## 5. Stops and targets
| Plan (best and worst 5%, both sides) | Average a slice | Yearly Sharpe |
|---|---|---|
| Now, limit-plan style: 1 ATR, 3R, 10 days | +0.56% | 0.62 |
| Now, squeeze: 2.5 ATR, 2R, 30 days | +2.24% | 0.86 |
| Now, swing: 3 ATR, 2R, 30 days | +2.80% | 1.06 |
| None, 7 days | +1.06% | 1.56 |
| Measured range: target where 1 week in 20 reaches, no stop | +1.24% | 1.80 |
| Measured range: stop where 1 week in 20 reaches | +0.93% | 1.41, worst slice -21% instead of -30% |

Measured on the hand-made score before the has-a-file trap (section 7) was cut out; that trap moves the pick book only from 65.5 to 62.3% a year. The ranges are honest: a "1 week in 10" level was touched 8.8% (longs) and 6.7% (shorts) of the time. In the book the target adds 0.36 Sharpe; a stop where 1 week in 50 reaches costs about nothing.
A short stop is capped at 60% away (60.7% a year against 62.3%, same Sharpe).

## 6. The book behind the claim
| | 2022 | 2023 | 2024 | 2025 | 2026 | a year | Sharpe | fall |
|---|---|---|---|---|---|---|---|---|
| **Claim: facts and signs picked each January from 36, 16 ways of picking averaged** | 4.7 | 23.1 | 43.3 | 64.1 | 48.8 | **35.4** | 1.50 | 22.4 |
| the same at 2x costs | -5.9 | 10.0 | 23.2 | 35.7 | 28.8 | 17.5 | 0.85 | 28.1 |
| Hand-made Flow score, same trades (hindsight in the facts) | 51.8 | 54.4 | 57.5 | 101.7 | 49.4 | 62.3 | 2.31 | 13.5 |

- Green days 53%, weeks 59%, months 73%. Worst day -5.1%, week -8.7%, month -12.4%. 260 weeks. The 16 ways: 18 to 52% a year.
- Luck: 60 twins (each coin wears another coin's score for good), run on one of the 16 ways (32.4% a year): mean -6.3% a year, best +8.7%. Bitcoin at the same swings as the hand-made book: 3.2% a year.
- Without 2025: 29.0%. That same one way: a day late 32.7%; known top 100 only 32.0%; without its 10 best coins 17.2%. 1 to 20 December 2026: -0.9% (all 16 averaged).
- Leverage: at 3x 115% a year on paper, a 56% fall, and about 1 chance in 10 to lose half within 3 years.
- Sameness: the claim is 0.64 (weekly) with the round 21 shared account, so a different bet by the 0.7 rule. The hand-made score is Flow Book v2 again (0.75): do not run both as if they were two edges.

**Tier: WIN** by the brief's rule, on thin margins at 2x costs. Plan on 20 to 35% a year.

## 7. What could break it
- **The has-a-file trap was here.** Open-interest files also exist for the month before a coin joins the top 100. With them the blind book showed 44.4% (best structure 68%); without them 35.4%. Flow Book v2 itself is not hurt (40.0 against 40.3%).
- Two ways of picking facts were built; the second after the first was seen. Both are in the average. The pick book's shape (10 a side, 7 days, stop, target) was set on the hand-made score over the same years.
- The profit is mostly shorts of weak small coins. A year like 2023 cuts it, and costs double quickly in thin coins.

## 8. Faults found
- `src/lemma/screener/learn.py`, `_walk`: a pick is scored from the close of its signal bar, not from the price when the scan ran. On 23 November the bar was 3 h 46 min old: ZEC plan 859.67, market 803.57; PROM 6.702 against 4.871. The learned screener weights read these outcomes.
- `src/lemma/brief/crypto.py` holds no coin picks, only a bull/bear verdict. The coin picks he sees are the screener's rows and limit plans.

Live source: Binance's free API and its public archive, already read every day by Flow Book v2; the ban list from `data/cache/coin_ban`. Files: `coin_rank.py`, `make_rules.py`, `rules.json`, `f1_book.py` (book),
`b10_clean.py`, `b5_blind.py`, `b6_family.py` (claim: run both with `clean`), `claim.py`, `trials.csv` (1,118 rows).
