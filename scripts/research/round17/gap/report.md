# Price gap lab: report (2026-12-22)

## Verdict
One rule passed its single sealed read: **A, the crash-gap inventory**. It makes little money, with small losses. Sealed (2024-01 to 2026-11): **+5.6% a year on the full account, 66% green days, 84% green weeks, worst day -0.32%, drawdown 0.51%**.
2025 made only +2.1% and 2026 (11 months) +3.2%. About 80% of the gross gain is funding; the crash-gap sale is the smaller part.

The fast trades (gap opens, closes within minutes) are not there for us. On one-minute bars they show 80 to 95% wins. Rebuilt from trade-by-trade files at a 5 second delay they win 27 to 30% of the time (45 to 48% with a kind fill). The high win rate came from the assumed fill.
A day record like "1,000 green, 1 red" was not found in any route. The best book here is about 2 green days for each red one.

## Finalists, design beside sealed (taker costs)
| | A design 2020-09 to 2023-12 | **A sealed 2024-01 to 2026-11** | B design | **B sealed** |
|---|---|---|---|---|
| Green days (days with a position) | 70.4% (odd quarters 68.4, even 72.2) | **66.2%** | 69.1% | **59.1%** |
| Green weeks | 90% | **84%** | 58% | 50% |
| Worst day | -0.43% | **-0.32%** | -0.18% | -0.07% |
| Win rate (break-even) | 73.7% (19%) | **66.4% (23%)** | 86.9% (19%) | 70.6% (33%) |
| Net a trade, median | +1.70%, +0.96% | **+0.93%, +0.55%** | +1.74%, +1.64% | +1.31%, +0.89% |
| Trades a year, mean hold | 334, 33 days | **233, 47 days** | 92, 4 days | 6, 3 days |
| Return a year, full capital | +15.2% | **+5.6%** | +6.1% | +0.3% |
| Drawdown, marked to market daily | 0.59% | **0.51%** | 0.22% | 0.15% |
| At 2x cost | +8.8%, 63% green | **+1.4%, 59% green** | +3.6% | +0.1% |
| Maker on the perp leg | +17.7%, 74% green | +7.2%, 70% green | +7.1% | +0.3% |
| Result | | **PASS, all 5 lines** | | **FAIL (17 trades of 20, green under 60%)** |

A by year: 2020 (4 months) +3.9%, 2021 +38.2%, 2022 +3.5%, 2023 +7.9% | 2024 +11.2%, 2025 +2.1%, 2026 +3.2%. Green days 77, 78, 59, 73 | 77, 60, 62%.
Sealed: mean green day +0.034%, mean red day -0.022%; 2.5% of days lose more than 0.05%. Longest red run 6 days, longest time under water 58 days. Red months 2 of 35. Without the best 10 days +4.8% a year.
Return is on all the money: spot paid in full with 75% of the account, 25% margin for the shorts, 30 equal pairs. B by year, sealed: 4, 6 and 7 trades.

## Rule A (`inventory.py`, code hash in FREEZE.md)
Hold up to 30 pairs: long the coin on Binance spot, short the same number of coins on its Binance perp.
- **Open** at the next hour's open: gap under 0.2%, 7-day and 3-day mean funding above 0, perp $5M+ and spot $1M+ a day, highest funding first.
- **Crash exit**, checked each closed minute: perp 1.5% or more below spot. Sell spot, buy the perp back, take the gap, come back when it is gone. No coin is borrowed.
- **Other exits:** 3-day funding under -0.10% a day, coin at 1.35x entry, 120 days.
- **Overlap:** it is a carry book, so it overlaps the lead's by design, but the daily correlation is 0.15. Same sealed window, lead's primary: +3.2% a year, 59% green, drawdown 4.41%, -0.2% at 2x cost. A was better on all four.

**What the crash exit adds.** Design +15.2% against +12.2% without it (drawdown 0.59 against 0.88%). Sealed +5.6% against +4.9% (0.51 against 0.34%: no drawdown gain). Small in the sealed years, and it depends on the fill:
| Crash fill (sealed, a year) | |
|---|---|
| Frozen: next minute's mean less 0.35% | +5.6% |
| 6 minutes late | +4.4% |
| Worst price of the whole minute on both legs | -2.0%, drawdown 7.3% |

Fill check on trade files, 60 random crash exits each: 5 seconds late at the worst price of that second, design sold a gap of 1.17%, sealed 1.62%. The book assumes 1.16% and 1.47% after slippage and the 0.35% surcharge.
All crash exits, no selection: design 459, net +2.36%, 88% win; sealed 179, net +1.50%, 83% win. (The "crash exits" line in the .txt files counts only exits filled under -1%, so it looks better.)
Controls on design: crash exits moved by random days +6.4 to +6.9% a year, 55% green; coins picked at random +12.2 to +12.8%.

## Edge map (spot-perp, 2020-23, closed hourly bars, `edge_map.csv`, `freq.csv`)
| Gap at the close | Events | Left at next open | Gain after 1 / 4 / 8 / 24 / 72 h (before 0.70% cost) |
|---|---|---|---|
| Perp above 0.3% | 6,483 | 0.22% | 0.10 / 0.12 / 0.13 / 0.13 / 0.14% |
| above 0.5% | 2,687 | 0.45% | 0.18 / 0.23 / 0.23 / 0.26 / 0.27% |
| above 1% | 355 | 1.05% | 0.47 / 0.69 / 0.66 / 0.69 / 0.76% |
| above 2% | 35 | 3.53% | 2.86 / 3.42 / 3.26 / 3.37 / 3.14% |
| Perp below 1% | 1,431 | 2.66% | 1.12 / 2.50 / 2.46 / 2.64 / 2.62% |
| below 2% | 688 | 5.00% | 2.61 / 4.94 / 4.82 / 5.16 / 5.10% |

Gaps above spot (no borrow needed) rarely beat cost, and most were in 2021. The rich side is perp BELOW spot, which needs a borrowed coin or a coin already held. That is why A holds inventory. Tiers and years are in `freq.csv`.

## Route tree
| Route | End |
|---|---|
| R1 gap convergence, hourly | 2020 +0.6%, 2021 +1.2% a trade; 2022-23 zero (46 trades). Two thirds funding. Fed into B |
| R1m same, one-minute | 90% wins on bars; -1.09% and 27% wins at 5 s. Dead: speed |
| R2 one to three stamps | Net -0.9 to +0.4%; the stamp does not pay four fills. Dead |
| R2b hot funding, up to 5 days | Finalist B, failed sealed: rates above 0.30% a stamp almost vanished |
| R3 staked ETH against ETH | 7 events. Dead. Cointegrated majors not rerun (round 9 has them losing) |
| R4 basket of many pairs | This is A |
| R5 Binance against Bybit perp | One-minute bars 88-91% wins; at 5 s -1.05%, 28% wins in 2022-23. Dead: speed |
| R6 settlement at delisting | Not run: I judged there were too few events, without counting them |
| R7 perp below spot with a borrow | Map only, no borrow history |
| R8 inventory | Finalist A, passed |
| R9 buy the crashed perp, hedge with the market | Wins 46-57%, mean +0.8 to +2% in 4 h before cost: a directional bet. Dead for this goal |
| R10 stablecoin under a dollar | 171 trades, +0.42%; two UST trades at -32% take nearly all of it; 10 trades in 2022-23. Dead |
| Predicting the crash gap | Best group 0.30% gross in 3 days against 0.70% cost. Dead |

## Worst cases
- **10 October 2025:** the book lost 0.32% that day, although A is built for crashes. 34 crash exits, net +0.28%, 56% wins: by the next minute some gaps had flipped sign.
- **Worst trade:** HOT -9.9% (design), CHZ -3.4% (sealed), of one pair (2.5% of the account). Worst dip in a pair: -8.8% design, -3.0% sealed.
- **Coin doubles:** the pair is closed at 1.35x entry. Open loss of all shorts peaked at 11% (design) and 10% (sealed) of the account, against 25% margin. Caps of 1.5x and 2x earn more but need money moved between wallets in time.
- **Delisted or halted leg:** 5 pairs in design, 12 sealed, booked out at the last hour both legs traded. A worse real exit is not modelled.

## Not tested
- Forced closing of winning shorts by the exchange (auto-deleveraging), exchange outages in a crash, order rejects, margin interest. These hit exactly when the crash exit fires.
- Sizes above a few thousand dollars a leg. The thinner leg traded a median $33k to $47k in the 10 seconds after a signal.
- The return was not compared with plain dollar interest; at +2 to +3% a year in 2025-26 that comparison matters.
- Memecoins are charged 10 bps, not the brief's 100. Left out, A makes +15.3% design and +5.3% sealed.

## Data and count
- 243 coins in design, 444 sealed. 218 perps have no Binance spot pair in the archive and are out (`excluded_*.csv`); 6 and 1 more had under 14 days with both legs. Token and hour check: `pairs_*.csv`. Return correlation at the same hour is 0.85 or higher in design and under 0.18 an hour off. 15 sealed coins show extreme gaps near delistings or wicks; the 11 of them that A traded add about 0.4% of the account in three years.
- Downloaded: one-minute bars for 11,231 design and 7,867 sealed coin-days (Binance archive), Bybit hourly and one-minute bars (public API), trade files for about 280 events.
- 394 cells looked at (`versions.csv`), some by-products of one run. Bug found on the way: the first R8 grid entered and left on funding every hour; fixed and rerun.
- Self-checks (`test_lab.py`): signals on data cut at the bar equal in 20 of 20; engine matches a hand-worked pair; 76 minute exits verified on closed minutes.

## For the lead
Paper-test A at small size if you want a low-drawdown book; its live need is a per-minute check of up to 30 pairs on both markets. Its sealed window is spent.
Files: `scripts/research/round17/gap/` (`ROUTES.md`, `FREEZE.md`, `inventory.py`, `hot.py`, `engine.py`, `desk.py`, `ticks.py`, `tick_exit.py`, `*_design.txt`, `*_sealed.txt`). `cache/` is git-ignored.
