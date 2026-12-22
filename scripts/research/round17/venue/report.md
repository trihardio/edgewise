# Cross-venue and dated futures lab: report (round 17, 2026-12-22)

**Verdict: nothing passes. Both frozen books failed their one sealed read, and every other route died in design. Put neither on paper.**
The income was real in 2021 and from late 2023 to 2024. It has since been competed away (Hyperliquid) or turned into short squeezes that end before the fees are earned back (Bybit).

## The two frozen books
One rule for both. Short the perp with the dearer funding and long the same coin on the other exchange, when the trailing 7-day funding difference repays all fees within 4 days (`FREEZE.md`, code `d963611f178a4ae7`, unchanged at both reads).
Book A is Binance against Bybit. Book B is Binance against Hyperliquid. Returns are on full capital, with both margins counted, fees, slippage and funding in.

| Pass item | A design 2021-23 | **A sealed 2024-01 to 2026-11** | B design 2023-06 to 2025-02 | **B sealed 2025-03 to 2026-11** |
|---|---|---|---|---|
| Net a year, 5% or more | +5.9% | **+2.7% fail** | +12.1% | **+0.3% fail** |
| Net a year at 2x cost, above 0 | +4.7% | **-0.3% fail** | +10.4% | **-0.1% fail** |
| Win rate, 65% or more (break-even) | 76% (8%) | **44% (30%) fail** | 95% (8%) | **56% (30%) fail** |
| Green days with a position, 60% or more | 64% | **55% fail** | 74% | **59% fail** |
| Drawdown marked daily, under 3% | 0.4% | **6.1% fail** | 0.3% | 0.9% pass |
| Trades, 30 or more | 33 | 81 pass | 41 | **9 fail** |
| **Items passed** | | **1 of 6** | | **1 of 6** |

| Also | A design | A sealed | B design | B sealed |
|---|---|---|---|---|
| Green weeks | 68% | 62% | 82% | 63% |
| Worst day | -0.2% | -1.7% | -0.2% | -0.9% |
| Net a trade | +3.3% | +0.61% | +4.1% | +0.43% |
| Trades a year | 11 | 28 | 23 | 5 |
| By year | 15.0 / 1.4 / 1.1 | 2024 +3.1, 2025 +7.8, 2026 -3.0 | 10.7 / 10.4 / 0.1 (2 months) | 2025 +0.6, 2026 -0.1 |
| By year at 2x cost | 12.9 / 1.0 / 0.2 | +1.6 / +4.4 / -7.0 | 9.5 / 8.8 / -0.2 | 0.0 / -0.2 |
| Without the best 10 days, a year | +4.7% | -0.15% | +10.2% | -0.6% |

Book B's 55.6% is 5 wins in 9 trades: too few to mean anything except that the chance is gone.

## Why A failed
1. **The spreads changed character.** In design 78% of signals were coins that longs were paying to hold; the median trade ran the full 60 days, won 84% and netted +3.2%.
   In the sealed years 68% of signals came with Binance funding negative, which is a short squeeze. The median one lasted 8.5 days, 42% ended within 5 days, and they won 38%.
2. **Fees were not earned back.** Those squeeze trades collected 1.03% of funding against 0.66% of cost, and the price gap moved 0.07% against them: +0.29% left.
   A 7-day average confirms a squeeze after most of it has paid. A signal one day later cuts the book to +0.4% a year.
3. **The tail is worse than design showed.** SIREN traded at 5.8x its open on 2026-04-04, on both exchanges, while the rule was short it on Bybit. That day drew up to 154% of the Bybit half of the capital.
   Without an instant top-up that leg is liquidated. The returns above do not include that loss, so the true result of A is worse than +2.7%.

## Why B failed
The typical funding gap between Hyperliquid and Binance fell from 10.0 bps a day in 2023 to 2.8 in 2024, 1.7 in 2025 and 1.3 in 2026. A trade needs 14.75 (6.75 for BTC and ETH).
The direction still holds: at 8 to 16 bps the next 14 days were positive 92% of the time, but paid 51 bps against 59 of cost. It is a true effect that is now smaller than its fees.

## Route tree
| Route | End | Why |
|---|---|---|
| 1 Binance against Bybit funding, with 5 (price gate) and 7 (carry against noise) | Frozen as A, failed sealed | Above |
| 1h Binance against Hyperliquid | Frozen as B, failed sealed | Above |
| 2a Short USDT quarterly, long spot, to delivery | Dead in design | Best odd-quarter return 2.9% a year; kill line 5% |
| 2b Same with the coin as margin | Dead in design | Best odd quarters 4.4% (even 9.4%). Every trade won, green days only 52 to 58%; 2021 made most of it |
| 2c Quarterly against perp | Dead in design | Up to +9.9% a year in odd quarters, -2.5% to +0.8% in even ones |
| 2d Binance against Bybit quarterly | Dead in design | Gap reached twice the cost in 19 of 22 contracts, for more than 1% of hours in only 11: at most 19 trades, under the 20 needed. No trades simulated |
| 3 USDC against USDT perp | Dead in design | Pays 35 bps in 14 days against about 60 of cost |
| 9 Coin-margined against USDT perp | Dead in design | 21 bps against 60 |
| 4 Rotation, 6 rolling carry, 8 best of three venues | Not built | Each stands on a route that died; slots were 34% (A) and 6% (B) full, so there was nothing to rotate |

## Versions
234 rule versions, all on design data, in `versions.csv`. After allowing for that many tries, A's design Sharpe was already no better than luck (deflated probability 0.00); B's was 0.95.
B still failed, because the market changed. That test cannot see this coming.

Checks: 20 random signals of A and all 9 of B recomputed on data cut at the decision bar, none differ. Random entry days in the same month, coin and side do as well as the rule in A (design 2.6% against 2.6%, sealed 1.3% against 0.6%), so the timing adds nothing.

## Not tested, and limits
- **Liquidation, auto-deleveraging, exchange failure and transfer delay are not in the returns.** The stress figures assume every leg hits its worst price at once.
- The 01:00 entry check was not run. Hyperliquid serves no hourly bars that far back, and the Bybit hourly download stopped at 31 of 187 coins. All fills are at the 00:00 open.
- B's design used 54 coins (its download was cut short, most-traded first); its sealed read covered 111. 57 sealed coins had no earlier file and so could first trade in mid-March 2025.
- Before B's read, funding for 1 to 3 March 2025 was missing for coins already liquid and was downloaded. No profit had been looked at.
- The frozen code prints only the count under 10 trades, so B's figures come from `read_b.py`, which applies the same formulas to the same 9 trades.
- OKX serves about three months of funding history: not used. Maker fees, and margin yield on idle cash, not tested.
- Sealed windows spent: A 2024-01 to 2026-11, B 2025-03 to 2026-11. The 2024-26 quarterly futures were never opened.

## Files
In `./scripts/research/round17/venue/`: `FREEZE.md`, `SEALED_A.txt`, `SEALED_B.txt`, `SEALED_B_table.txt`, `ROUTES.md`, `versions.csv`, `trades_A_sealed.csv`, `trades_B_sealed.csv`;
code `spread.py`, `rules.py`, `final.py` (frozen), `dated.py`, `swap.py`, `box.py`, `checks.py`, `postmortem.py`, `read_b.py`, `dl.py`, `fill_hl.py`. Downloads are in `data/`, git-ignored.
